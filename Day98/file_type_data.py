OTHERS = "Others"

# Each subfolder with the file extensions that belong in it. Files with any other extension go to OTHERS.
FILE_TYPES = {
    "Images": [
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".tif", ".tiff", ".ico", ".heic", ".avif", ".psd",
        ".raw", ".cr2", ".nef",
    ],
    "Documents": [
        ".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md", ".tex", ".ppt", ".pptx", ".odp", ".epub", ".mobi",
    ],
    "Spreadsheets": [".xls", ".xlsx", ".xlsm", ".ods", ".csv", ".tsv"],
    "Music": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma", ".opus", ".mid", ".midi"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm", ".flv", ".m4v", ".mpg", ".mpeg", ".3gp"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".iso"],
    "Code": [
        ".py", ".ipynb", ".js", ".ts", ".jsx", ".tsx", ".html", ".htm", ".css", ".java", ".c", ".cpp", ".h", ".cs",
        ".go", ".rs", ".rb", ".php", ".sql", ".json", ".xml", ".yaml", ".yml", ".sh", ".bat", ".ps1",
    ],
    OTHERS: [],
}

SHORTCUT_EXTENSIONS = [".lnk", ".url", ".website", ".appref-ms"]
UNFINISHED_DOWNLOAD_EXTENSIONS = [".crdownload", ".part", ".partial", ".tmp", ".download", ".opdownload"]
