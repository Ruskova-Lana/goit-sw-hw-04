import asyncio
import logging
import shutil
from argparse import ArgumentParser
from pathlib import Path


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


async def copy_file(file_path: Path, output_folder: Path) -> None:
    try:
        extension = file_path.suffix.lower().lstrip(".")
        if not extension:
            extension = "no_extension"

        target_dir = output_folder / extension
        await asyncio.to_thread(
            target_dir.mkdir,
            parents=True,
            exist_ok=True
        )

        target_file = target_dir / file_path.name

        if await asyncio.to_thread(target_file.exists):
            stem = file_path.stem
            suffix = file_path.suffix
            counter = 1

            while True:
                new_name = f"{stem}_{counter}{suffix}"
                new_target = target_dir / new_name
                if not await asyncio.to_thread(new_target.exists):
                    target_file = new_target
                    break
                counter += 1

        logging.info(f"Copying {file_path} -> {target_file}")

        await asyncio.to_thread(
            shutil.copy2,
            file_path,
            target_file
        )

    except Exception as e:
        logging.error(
            f"Error copying file {file_path}: {e}"
        )


async def read_folder(source_folder: Path, output_folder: Path) -> None:
    tasks = []

    try:
        items = await asyncio.to_thread(
            lambda: list(source_folder.iterdir())
        )

        for item in items:
            if item.is_dir():
                tasks.append(
                    read_folder(item, output_folder)
                )
            elif item.is_file():
                tasks.append(
                    copy_file(item, output_folder)
                )

        if tasks:
            await asyncio.gather(*tasks)

    except Exception as e:
        logging.error(
            f"Error reading folder {source_folder}: {e}"
        )


async def main() -> None:
    parser = ArgumentParser(
        description="Async file sorter by extension"
    )

    parser.add_argument(
        "source",
        type=Path,
        help="Source folder"
    )

    parser.add_argument(
        "output",
        type=Path,
        help="Output folder"
    )

    args = parser.parse_args()

    if not args.source.exists() or not args.source.is_dir():
        logging.error("Source folder is invalid")
        return

    await asyncio.to_thread(
        args.output.mkdir,
        parents=True,
        exist_ok=True
    )

    await read_folder(args.source, args.output)

    logging.info("Sorting completed.")


if __name__ == "__main__":
    asyncio.run(main())