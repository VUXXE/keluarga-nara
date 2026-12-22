"""Episode 1, 60-second edit. All positions are centiseconds, measured from frame 1."""
from dataclasses import dataclass
from pathlib import Path
import json

VO = Path(__file__).resolve().parent / "vo"
TAKES = ("hit1_nara_ibu.wav", "hit2_narrator_ayah.wav", "hit3_nara_ibu.wav")
RECORDS = [json.loads((VO / f"hit{i}_lines.json").read_text()) for i in range(1, len(TAKES)+1)]


@dataclass(frozen=True)
class Line:
    take: int
    index: int
    beat: int            # first spoken word in the edit
    cut: tuple           # source in/out including breaths and laughter
    gain: float          # dB trim before normalization
    onsets: tuple        # source word starts, followed by end of caption
    pitch: float = 1.0   # small register match between sessions, preserve duration

    @property
    def offset(self):
        return self.beat - self.onsets[0]

    @property
    def speaker(self):
        return RECORDS[self.take-1][self.index]["speaker"]

    @property
    def words(self):
        spoken = RECORDS[self.take-1][self.index]["text"].replace("<laugh> ", "")
        return spoken.replace("Empat puluh tujuh", "47").replace("Rumah yang", "…rumah yang").split()


# Times are measured on the WAVs, including the different pauses between speakers.
# The first two files end with a 161 ms non-audio trailer, excluded here.
LINES = [
    Line(2, 0, 200, (0, 550), 0, (0, 80, 100, 127, 236, 258, 280, 308, 350, 365, 390, 428, 477)),
    Line(1, 0, 755, (0, 328), -4.5, (0, 78, 105, 132, 158, 191, 218, 305)),
    Line(1, 1, 1075, (328, 957), .5, (358, 400, 462, 493, 522, 650, 678, 700, 742, 759, 840, 859, 897, 936)),
    Line(1, 2, 1670, (957, 1114), -1.5, (987, 1014, 1030, 1091)),
    Line(1, 3, 1794, (1114, 1302), 0, (1142, 1168, 1204, 1221, 1286)),
    Line(3, 0, 1959, (0, 200), -2, (0, 58, 94, 172)),
    Line(2, 1, 2160, (628, 1156), 0, (666, 693, 779, 817, 927, 1011, 1032, 1062, 1114)),
    Line(1, 4, 2620, (1302, 1410), -1.5, (1333, 1408)),
    Line(2, 2, 2740, (1156, 1308), .5, (1208, 1287)),
    Line(3, 1, 2905, (229, 428), -.3, (256, 311, 342, 395), 1.045),
    Line(3, 2, 3088, (437, 588), 1.7, (476, 518, 564)),
    Line(3, 3, 3364, (593, 810), 2.4, (623, 675, 716, 777), 1.10),
    Line(3, 4, 3544, (822, 1027), 2.1, (845, 880, 904, 956, 1003)),
    Line(1, 5, 3722, (1410, 1554), .5, (1440, 1459, 1479, 1496, 1568)),
    Line(3, 5, 3895, (1027, 1355), 2.5, (1060, 1122, 1166, 1245, 1275, 1338), 1.065),
    Line(3, 6, 4194, (1355, 1694), 2.3, (1381, 1417, 1485, 1518, 1548, 1607, 1667)),
    Line(3, 7, 4503, (1694, 1940), 2.1, (1725, 1746, 1774, 1850, 1876, 1910), 1.06),
    Line(3, 8, 4719, (1940, 2141), 1.7, (1974, 2003, 2032, 2122)),
    Line(3, 9, 4908, (2141, 2280), -.3, (2176, 2225, 2268)),
    Line(3, 10, 5116, (2280, 2483), 1, (2394, 2478)),
    Line(2, 3, 5269, (1308, 1723), 0, (1358, 1376, 1398, 1418, 1500, 1526, 1556, 1593, 1664, 1739)),
]


def captions():
    cues = []
    for line in LINES:
        words = line.words
        times = [t + line.offset for t in line.onsets]
        if len(times) != len(words)+1 or any(a >= b for a,b in zip(times, times[1:])):
            raise ValueError(f"Word times no longer match {words!r}")
        if cues and times[0] < cues[-1][1]:
            raise ValueError(f"Overlapping dialogue at {words!r}")
        cues.extend((a,b,line.speaker,word) for a,b,word in zip(times,times[1:],words))
    return cues
