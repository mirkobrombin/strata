"""The tsunami calculation from Python, through the C interface of the shared library. Needs Python 3.8 or later and no other package.

Build the library in the folder above this one:
    foundationc build-library . -o build/library --kind shared

Then, from this folder, with the two files of heights of METHOD.md:
    python3 tsunami.py ../build/library/lib/libtsunami.so pacific5.i16 japan1.i16 ../data 60
"""
import ctypes, csv, pathlib, sys

F64 = ctypes.POINTER(ctypes.c_double)


class Library:
    def __init__(self, path):
        c = self.c = ctypes.CDLL(str(path))
        size, whole, number, handle, text, flag = ctypes.c_size_t, ctypes.c_int32, ctypes.c_double, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool
        for name, result, arguments in (
            ("open", handle, (text, size, text, size, text, whole, flag, flag, whole, whole)),
            ("close", None, (handle,)), ("tell", number, (handle, whole)), ("advance", None, (handle,)), ("watch", None, (handle, number)),
            ("level", number, (handle, number, number)), ("field", None, (handle, whole, ctypes.POINTER(ctypes.c_float))),
            ("correct", flag, (F64, size, number, number, text, text, whole, number)), ("measure", flag, (F64, F64, size, F64)),
        ):
            function = getattr(c, "tsunami_" + name)
            function.restype, function.argtypes = result, arguments

    def measure(self, computed, record):
        """Compares two lists with a level for each minute. A missing level is a NaN."""
        n = min(len(computed), len(record))
        line, out = ctypes.c_double * n, (ctypes.c_double * 11)()
        if not self.c.tsunami_measure(line(*computed[:n]), line(*record[:n]), n, out):
            return None
        names = "arrival_record crest_record height_record arrival_computed crest_computed height_computed error_m error three_hours delay shape"
        return dict(zip(names.split(), out))


class Ocean:
    """The Pacific at rest before a rupture. `minutes` is the size of a cell in arc-minutes."""

    def __init__(self, library, heights, near, fault, minutes, floods=False, nested=False):
        self.c = library.c
        self.at = self.c.tsunami_open(heights, len(heights), near, len(near), fault, minutes, floods, nested, 0, 1)
        if not self.at:
            raise ValueError("the table of the rupture cannot be read")
        self.step, self.rows, self.columns = self.c.tsunami_tell(self.at, 0), int(self.c.tsunami_tell(self.at, 2)), int(self.c.tsunami_tell(self.at, 3))
        self.minute = 0

    def advance(self):
        """Goes on by one minute."""
        for _ in range(round(60 / self.step)):
            self.c.tsunami_advance(self.at)
        self.minute += 1
        self.c.tsunami_watch(self.at, self.minute)

    def level(self, latitude, longitude):
        return self.c.tsunami_level(self.at, latitude, longitude)

    def field(self, which=0):
        """Rows from the south: 0 the level, 1 the highest level so far, 2 the minute of the arrival. The result has the buffer protocol, so
        numpy.frombuffer(ocean.field(), "f4").reshape(ocean.rows, ocean.columns) takes it as it is."""
        out = (ctypes.c_float * (self.rows * self.columns))()
        self.c.tsunami_field(self.at, which, out)
        return out

    def close(self):
        self.c.tsunami_close(self.at)


def table(path):
    with open(path, newline="") as lines:
        rows = list(csv.reader(line for line in lines if not line.startswith("#")))
    return rows[0], [[float(x) if x else float("nan") for x in row] for row in rows[1:]]


if __name__ == "__main__":
    library, heights, near, data, minutes = sys.argv[1:]
    data = pathlib.Path(data)
    ocean = Ocean(Library(library), pathlib.Path(heights).read_bytes(), pathlib.Path(near).read_bytes(), (data / "fault.csv").read_bytes(), 20)
    for _ in range(int(minutes)):
        ocean.advance()
    for buoy, latitude, longitude in table(data / "stations.csv")[1]:
        print(f"{buoy:.0f},{ocean.level(latitude, longitude)!r}")
    print("highest level", max(x for x in ocean.field(1) if x == x))
    ocean.close()
