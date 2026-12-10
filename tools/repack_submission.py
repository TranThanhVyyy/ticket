from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORTS = PROJECT_ROOT.parent / "reports"
SOURCE = REPORTS / "FINAL_SUBMISSION_CURRICULUM"
TARGET = REPORTS / "TranThanhVy_RS183137_TicketDesk_Curriculum_Final.zip"

with ZipFile(TARGET, "w", compression=ZIP_DEFLATED) as archive:
    for path in sorted(SOURCE.rglob("*")):
        if path.is_file():
            archive.write(path, path.relative_to(SOURCE).as_posix())

with ZipFile(TARGET) as archive:
    bad = archive.testzip()
    if bad:
        raise SystemExit(f"Invalid ZIP member: {bad}")
    print(f"Packed {len(archive.namelist())} files into {TARGET}")
