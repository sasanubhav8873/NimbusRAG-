from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import (
    GOOGLE_CREDENTIALS_PATH,
    GOOGLE_TOKEN_PATH,
    GOOGLE_DRIVE_FOLDER_ID,
    GOOGLE_SCOPES,
)


class GoogleDriveConnector:

    def __init__(self):
        self.service = self.authenticate()

    def authenticate(self):
        credentials = None

        if GOOGLE_TOKEN_PATH.exists():
            credentials = Credentials.from_authorized_user_file(
                str(GOOGLE_TOKEN_PATH),
                GOOGLE_SCOPES,
            )

        if not credentials or not credentials.valid:

            if (
                credentials
                and credentials.expired
                and credentials.refresh_token
            ):
                credentials.refresh(Request())

            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(GOOGLE_CREDENTIALS_PATH),
                    GOOGLE_SCOPES,
                )

                credentials = flow.run_local_server(port=0)

            GOOGLE_TOKEN_PATH.write_text(
                credentials.to_json()
            )
            GOOGLE_TOKEN_PATH.chmod(0o600)

        return build("drive", "v3", credentials=credentials)

    def list_files(self, folder_id=None, folder_path=""):

        folder_id = folder_id or GOOGLE_DRIVE_FOLDER_ID

        if not folder_id:
            raise ValueError("Google Drive folder ID is missing")

        files = []
        page_token = None

        while True:

            response = self.service.files().list(
                q=f"'{folder_id}' in parents and trashed = false",
                fields=(
                    "nextPageToken, "
                    "files(id, name, mimeType, modifiedTime, "
                    "size, md5Checksum, webViewLink)"
                ),
                pageSize=100,
                pageToken=page_token,
            ).execute()

            for item in response.get("files", []):

                if item["mimeType"] == (
                    "application/vnd.google-apps.folder"
                ):
                    files.extend(
                        self.list_files(
                            item["id"],
                            f"{folder_path}{item['name']}/",
                        )
                    )

                else:
                    item["folder_path"] = folder_path
                    item["source"] = "gdrive"
                    files.append(item)

            page_token = response.get("nextPageToken")

            if not page_token:
                break

        return files

    def download_file(self, file):

        file_id = file["id"]
        mime_type = file["mimeType"]

        # Native Google Docs must be exported
        if mime_type == "application/vnd.google-apps.document":

            return self.service.files().export(
                fileId=file_id,
                mimeType="text/plain",
            ).execute(num_retries=3)

        # Download regular files
        return self.service.files().get_media(
            fileId=file_id
        ).execute(num_retries=3)


if __name__ == "__main__":

    connector = GoogleDriveConnector()
    files = connector.list_files()

    print(f"\nTotal files found: {len(files)}\n")

    for file in files:
        print(
            f"{file['folder_path']}{file['name']}"
            f" | {file['mimeType']}"
        )
