from connectors.google_drive import GoogleDriveConnector
from processing.parser import DocumentParser


connector = GoogleDriveConnector()
files = connector.list_files()

success = 0
skipped = 0
failed = 0

for file in files:

    name = file["name"]
    mime_type = file["mimeType"]
    folder = file["folder_path"]

    # Exclude restricted and outdated documents
    if folder.startswith(("Restricted/", "Archive/")):
        print(f"[SKIPPED] {name}: Excluded folder")
        skipped += 1
        continue

    if mime_type not in DocumentParser.SUPPORTED_TYPES:
        print(f"[SKIPPED] {name}: Unsupported type")
        skipped += 1
        continue

    try:
        content = connector.download_file(file)

        text = DocumentParser.parse(
            content,
            mime_type,
        )

        print(f"[SUCCESS] {name} | {len(text)} characters")

        success += 1

    except Exception as error:
        print(f"[FAILED] {name}: {error}")
        failed += 1


print("\n--- PROCESSING SUMMARY ---")
print(f"Total: {len(files)}")
print(f"Successful: {success}")
print(f"Skipped: {skipped}")
print(f"Failed: {failed}")
