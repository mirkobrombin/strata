"""check.py [PAGE...]: compiles and runs the programs of the guide and compares what they print with the text below them.

Needs `foundationc` and `cc` in the path. With --write it puts the printed texts into the pages.
A block of code that starts with a package line begins a new project. A comment before a block says something about it:
    <!-- file NAME -->      the block is this file of the project
    <!-- fails CODE -->     the program does not compile, with this error
    <!-- example PATH -->   the block shows a program of this repository
    <!-- needs MODULE -->   the block runs only when Python has this module
    <!-- skip -->           the block is not run
A `sh` block runs in the folder of the project. The `text` block below holds what it prints.
"""
import hashlib, importlib.util, os, pathlib, re, shutil, subprocess, sys

guide = pathlib.Path(__file__).resolve().parent
work = guide / "build"
fence = re.compile(r"((?:<!-- [^\n]* -->\n)?)```(\w+)\n(.*?)```\n", re.S)
version = re.search(r"^version (\S+)", (guide.parent / "foundation.package").read_text(), re.M).group(1)
manifest = """format foundation.package/v1
name example
version 1.0.0
language 1
source src
%sdependency strata.science {version} path {science}
dependency strata.science.files {version} path {science}/files
dependency science.math ^0.1.0 registry foundation
"""


def lock(science, name, library):
    known = re.search(r"package science.math .*\n", (guide.parent / "foundation.lock").read_text()).group()
    lines = f"format foundation.lock/v1\nroot {name} 1.0.0\ntarget linux\n{library}{known}"
    for package, path in (("strata.science", science), ("strata.science.files", science + "/files")):
        lines += f"package {package} {version} sha256:{'0' * 64} path {path}\n"
    pairs = [(name, "science.math"), (name, "strata.science"), (name, "strata.science.files"), ("strata.science", "science.math"), ("strata.science.files", "science.math"), ("strata.science.files", "strata.science")]
    return lines + "".join(sorted(f"edge {a} {b}\n" for a, b in pairs))


def run(command, folder):
    done = subprocess.run(command, cwd=folder, shell=isinstance(command, str), capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def start(folder, source, library):
    shutil.rmtree(folder, ignore_errors=True)
    (folder / "src").mkdir(parents=True)
    science = os.path.relpath(guide.parent, folder)
    (folder / "src/main.fn").write_text(source)
    (folder / "foundation.package").write_text((manifest % ("native_library c\nnative_name example\n" if library else "")).format(science=science, version=version))
    native = "native c example - sha256:" + hashlib.sha256(b"foundation.native-library/v1\nexample\n-\nlinux\n").hexdigest() + "\n" if library else ""
    (folder / "foundation.lock").write_text(lock(science, "example", native))
    return run(["foundationc", "package", "refresh-paths", "."], folder)


def check(page, write):
    words, faults, folder, printed, files, count = page.read_text(), [], None, None, [], 0
    out, at = "", 0
    for block in fence.finditer(words):
        note, language, body = block.groups()
        kind, _, rest = note.removeprefix("<!-- ").removesuffix(" -->\n").partition(" ")
        shown = block.group()
        if kind == "example":
            source = (guide / rest).resolve()
            body = source.read_text()
            shown = f"{note}```{language}\n{body}```\n"
            if not write and shown != block.group():
                faults.append(f"{rest} is another text")
        if kind == "file":
            files.append((rest, body))
            if folder and language != "csv":
                (folder / rest).write_text(body)
                files.clear()
        elif language == "text" and printed is not None:
            shown = f"```text\n{printed}```\n"
            if not write and printed != body:
                faults.append(f"prints\n{printed}where the page has\n{body}")
            printed = None
        elif language == "foundation" and body.startswith("package "):
            count += 1
            folder = work / page.stem / str(count)
            library = "extern c fn" in body and "fn main" not in body
            code, told, error = start(folder, body, library)
            if code:
                faults.append(f"program {count}: {told}{error}")
            for name, content in files:
                (folder / name).write_text(content)
            files.clear()
            if kind == "fails":
                code, told, error = run(["foundationc", "check", "."], folder)
                if code == 0 or rest not in told + error:
                    faults.append(f"program {count} should fail with {rest}: {told}{error}")
            elif library:
                pass
            elif kind != "example":
                code, printed, error = run(["foundationc", "run", "."], folder)
                if code:
                    faults.append(f"program {count}: {printed}{error}")
        elif language in ("sh", "python") and folder and kind != "skip":
            if kind != "needs" or importlib.util.find_spec(rest):
                code, printed, error = run(body if language == "sh" else ["python3", "-c", body], folder)
                if code:
                    faults.append(f"{body}{printed}{error}")
            else:
                printed = None
                print(f"{page.name}: a block needs {rest}")
        out += words[at:block.start()] + shown
        at = block.end()
        if folder:
            for picture in re.findall(r"<!-- picture (\S+) -->", words):
                if (folder / picture).exists():
                    if write:
                        shutil.copy(folder / picture, guide / picture)
                    elif (folder / picture).read_bytes() != (guide / picture).read_bytes():
                        faults.append(f"{picture} is another picture")
    if write and out + words[at:] != words:
        page.write_text(out + words[at:])
    print(f"{page.name}: {count} programs, {len(faults)} faults")
    for fault in dict.fromkeys(faults):
        print(fault)
    return not faults


names = [name for name in sys.argv[1:] if name != "--write"]
pages = [guide / name for name in names] or sorted(guide.glob("*.md"))
sys.exit(0 if all([check(page, "--write" in sys.argv) for page in pages]) else 1)
