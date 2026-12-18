import logging
import subprocess
import sys
lazy from collections.abc import Sequence
lazy from pathlib import Path

from build_kernel.utils.utils import resolve_path


class Commands:
    def __init__(self, cwd: Path = Path(".")):
        self.cwd: Path = cwd

    def make(
        self,
        target: str,
        procs: int = 1,
        make_args: dict[str, str] | None = None,
        cwd: Path | None = None,
    ) -> None:
        final_cmd = ["make", "-j", str(procs)]
        if make_args:
            final_cmd.extend([f"{k}={v}" for k, v in make_args.items()])
        final_cmd.append(target)
        self.execute(final_cmd, cwd=cwd)

    def git_clone(
        self,
        url: str,
        dest: Path,
        ref: str | None,
        is_ref_a_branch: bool = False,
        depth: int = 1,
        raise_if_failed: bool = True,
    ) -> None:
        cmd = ["git", "clone", "--recursive"]
        if depth > 0:
            cmd.append(f"--depth={depth}")
        if ref and is_ref_a_branch:
            cmd.append(f"--branch={ref}")
        self.execute(
            [
                *cmd,
                url,
                resolve_path(dest, self.cwd).as_posix(),
            ],
            raise_if_failed=raise_if_failed,
        )
        if ref and not is_ref_a_branch:
            self.execute(
                ["git", "checkout", ref],
                cwd=dest,
                raise_if_failed=raise_if_failed,
            )

    def execute(
        self,
        prog: Sequence[str | Path],
        raise_if_failed: bool = True,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
        capture_output: bool = False,
    ) -> tuple[int, str | None, str | None]:
        logging.debug(f"Running process {prog}")
        out = subprocess.run(
            [str(item) for item in prog],
            cwd=cwd or self.cwd,
            env=env,
            capture_output=capture_output,
            stdout=None if capture_output else sys.stdout,
            stderr=None if capture_output else sys.stderr,
        )
        if raise_if_failed and out.returncode != 0:
            logging.error(
                "^^^^^^^^^^^^^^^ Look above this line for the command error ^^^^^^^^^^^^^^^"
            )
            raise Exception(
                f"Command {prog} has failed with error {out.returncode}, see errors above"
            )
        logging.debug(f"Process {prog} returned with code {out.returncode}")
        return (
            out.returncode,
            out.stdout.decode() if out.stdout else None,
            out.stderr.decode() if out.stderr else None,
        )
