from __future__ import annotations

import argparse
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from organizer.config import load_config
from organizer.logger import setup_logger
from organizer.mover import move_file, wait_until_stable
from organizer.rules import pick_category


def organize_one_file(path: Path, *, rules, destination_folder: Path, dry_run: bool, logger) -> None:
    if not path.exists() or not path.is_file():
        return

    # skip hidden/temp files
    if path.name.startswith("~") or path.name.startswith("."):
        return

    # ignore common system / noisy files
    ignore_names = {"desktop.ini", "thumbs.db", ".ds_store", "ds_store"}

    if path.name.lower() in ignore_names:
        return

    # ignore partial download / temp extensions
    ignore_exts = {".crdownload", ".tmp", ".part"}
    if path.suffix.lower() in ignore_exts:
        return

    # avoid moving our own log file / destination folder contents
    try:
        if destination_folder in path.resolve().parents:
            return
    except Exception:
        pass

    stable = wait_until_stable(path)
    if not stable:
        logger.info(f"SKIP (not stable yet): {path.name}")
        return

    category = pick_category(path.name, rules)
    dest_dir = destination_folder / category
    dest_path = move_file(path, dest_dir, dry_run=dry_run)

    if dry_run:
        logger.info(f"DRY-RUN: {path.name} -> {category}/{dest_path.name}")
    else:
        logger.info(f"MOVED: {path.name} -> {category}/{dest_path.name}")


def organize_once(watch_folder: Path, *, rules, destination_folder: Path, dry_run: bool, recursive: bool, logger) -> None:
    if recursive:
        files = [p for p in watch_folder.rglob("*") if p.is_file()]
    else:
        files = [p for p in watch_folder.glob("*") if p.is_file()]

    for f in files:
        organize_one_file(f, rules=rules, destination_folder=destination_folder, dry_run=dry_run, logger=logger)


class Handler(FileSystemEventHandler):
    def __init__(self, *, rules, destination_folder: Path, dry_run: bool, logger) -> None:
        self.rules = rules
        self.destination_folder = destination_folder
        self.dry_run = dry_run
        self.logger = logger

    def on_created(self, event):
        if event.is_directory:
            return
        path = Path(event.src_path)
        organize_one_file(
            path,
            rules=self.rules,
            destination_folder=self.destination_folder,
            dry_run=self.dry_run,
            logger=self.logger,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart Folder Organizer")
    parser.add_argument("--config", default="config.yaml", help="Path to config.yaml")
    parser.add_argument("--once", action="store_true", help="Run once and exit (no watching)")
    parser.add_argument("--dry-run", action="store_true", help="Override config: do not move files")
    args = parser.parse_args()

    cfg = load_config(args.config)

    watch_folder = cfg.watch_folder.resolve()
    destination_folder = cfg.destination_folder.resolve()
    dry_run = True if args.dry_run else cfg.mode.dry_run
    recursive = cfg.mode.recursive

    logger = setup_logger(Path("logs"))

    if not watch_folder.exists():
        raise FileNotFoundError(f"watch_folder does not exist: {watch_folder}")

    logger.info(f"Watching: {watch_folder}")
    logger.info(f"Destination: {destination_folder}")
    logger.info(f"Mode: {'DRY-RUN' if dry_run else 'MOVE'} | recursive={recursive}")

    if args.once:
        organize_once(
            watch_folder,
            rules=cfg.folders,
            destination_folder=destination_folder,
            dry_run=dry_run,
            recursive=recursive,
            logger=logger,
        )
        logger.info("Done (once).")
        return

    event_handler = Handler(rules=cfg.folders, destination_folder=destination_folder, dry_run=dry_run, logger=logger)
    observer = Observer()
    observer.schedule(event_handler, str(watch_folder), recursive=recursive)
    observer.start()

    try:
        logger.info("Organizer running. Press Ctrl+C to stop.")
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping...")
    finally:
        observer.stop()
        observer.join()


if __name__ == "__main__":
    main()
