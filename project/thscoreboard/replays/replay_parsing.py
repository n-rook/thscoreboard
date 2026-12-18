import dataclasses
from typing import List, Optional
import datetime
from kaitaistruct import KaitaiStructError

from replays.lib import time
from . import game_ids
from .kaitai_parsers import th06
from .kaitai_parsers import th06c
from .kaitai_parsers import th06nc
from .kaitai_parsers import th06nc_108
from .kaitai_parsers import th07
from .kaitai_parsers import th08
from .kaitai_parsers import th09
from .kaitai_parsers import th095_encrypted
from .kaitai_parsers import th125_encrypted
from .kaitai_parsers import th10
from .kaitai_parsers import th11
from .kaitai_parsers import th12
from .kaitai_parsers import th128
from .kaitai_parsers import th13
from .kaitai_parsers import th14
from .kaitai_parsers import th143_encrypted
from .kaitai_parsers import th15
from .kaitai_parsers import th16
from .kaitai_parsers import th17
from .kaitai_parsers import th18
from .kaitai_parsers import th20
from .kaitai_parsers import alco
from .kaitai_parsers import th_modern
from .kaitai_parsers import th_modern_20_header
from .kaitai_parsers import th08_userdata
from .kaitai_parsers import alco_userdata

import math
import logging
import tsadecode as td


class Error(Exception):
    pass


class BadReplayError(Error):
    pass


class UnsupportedGameError(Error):
    pass


class UnsupportedReplayError(Error):
    pass


# when adding new fields, they must be appended to the bottom regardless of the order you'd actually like them to be in
#   otherwise python throws a fit, there's probably a good reason but I don't know it
@dataclasses.dataclass
class ReplayStage:
    stage: int = None
    score: int = None
    piv: int = None
    graze: int = None
    point_items: int = None
    power: int = None
    lives: Optional[int] = None
    life_pieces: Optional[int] = None
    bombs: Optional[int] = None
    bomb_pieces: Optional[int] = None
    th06_rank: int = None
    th07_cherry: int = None
    th07_cherrymax: int = None
    th09_p1_cpu: bool = None
    th09_p2_cpu: bool = None
    th09_p2_shot: str = None
    th09_p2_score: int = None
    th128_motivation: int = None
    th128_perfect_freeze: int = None
    th128_frozen_area: float = None
    th13_trance: int = None
    extends: int = None
    th16_season_power: int = None
    misses: int = None

    def __getitem__(self, item):
        return getattr(self, item)


@dataclasses.dataclass
class ReplayInfo:
    game: str
    shot: str
    score: int
    timestamp: datetime.datetime
    """The timestamp for the replay.

    This field is an aware datetime.
    """

    name: str
    replay_type: int

    difficulty: Optional[int] = None
    route: Optional[str] = None

    spell_card_id: Optional[int] = None
    scene_game_level: Optional[int] = None
    scene_game_scene: Optional[int] = None

    stages: List[ReplayStage] = dataclasses.field(default_factory=list)
    slowdown: Optional[float] = None
    version: Optional[str] = None

    # Equipment chosen at the beginning of the game.
    # This is currently only used in th20, in which it is the stones selected
    # by the player.
    # The order is significant; in th20, the first incident stone is the "main"
    # stone.
    equipment: tuple[str, ...] = dataclasses.field(default_factory=tuple)

    @property
    def spell_card_id_format(self):
        """Get frontend formatted spellcard id (1-indexed instead of 0-indexed)"""
        return self.spell_card_id + 1 if self.spell_card_id is not None else None

    def __post_init__(self):
        if self.timestamp.tzinfo is None:
            # Why require the datetime be aware?
            # Basically, it's because Python timezone handling is a disaster.
            # datetimes without explicit timezone info tend to be converted
            # in weird ways by builtin methods, so it's way too easy to
            # accidentally apply a timezone correction twice.
            raise ValueError("timestamp datetime must be aware")


# piv is stored with extra precision, we trunctate the value to what is shown ingame
def convert_stored_PIV_to_displayed(game_id: str, piv: int) -> int:
    if game_id in ["th12", "th128", "th13", "th14", "th15", "th16", "th17", "th18"]:
        return (math.trunc(piv / 1000)) * 10
    if game_id in ["th20"]:
        # TH20 PIV values can only be stored as integers, so divide by 50 to use a
        # human-readable scale, then convert back to a decimal scale for display.
        return int(piv / 50)
    return piv


def _Parse06(rep_raw):
    cryptdata = bytearray(rep_raw[15:])
    td.decrypt06(cryptdata, rep_raw[14])
    replay = th06.Th06.from_bytes(cryptdata)

    shots = ["ReimuA", "ReimuB", "MarisaA", "MarisaB"]

    rep_stages = []

    enumerated_non_dummy_stages = [
        (i, _pointer.body)
        for i, _pointer in enumerate(replay.file_header.stage_offsets)
        if _pointer.body
    ]
    # TH06 stores stage data values from the start of the stage but score from the end
    for (i, current_stage), (j, next_stage) in zip(
        enumerated_non_dummy_stages, enumerated_non_dummy_stages[1:] + [(None, None)]
    ):
        s = ReplayStage(stage=i + 1, score=current_stage.score)
        if next_stage is not None:
            s.power = next_stage.power
            s.lives = next_stage.lives
            s.bombs = next_stage.bombs
            s.th06_rank = next_stage.rank

        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and rep_raw[7] != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH06,
        shot=shots[rep_raw[6]],
        difficulty=rep_raw[7],
        score=replay.file_header.score,
        timestamp=time.strptime(replay.file_header.date, "%m/%d/%y"),
        name=replay.file_header.name.replace("\x00", ""),
        slowdown=replay.file_header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
        version="1.02",
    )

    return r


def _Parse06c(rep_raw):
    cryptdata = bytearray(rep_raw[15:])
    td.decrypt06(cryptdata, rep_raw[14])
    replay = th06c.Th06c.from_bytes(cryptdata)

    shots = ["ReimuA", "ReimuB", "MarisaA", "MarisaB"]

    rep_stages = []

    enumerated_non_dummy_stages = [
        (i, _pointer.body)
        for i, _pointer in enumerate(replay.file_header.stage_offsets)
        if _pointer.body
    ]
    # TH06 stores stage data values from the start of the stage but score from the end
    for (i, current_stage), (j, next_stage) in zip(
        enumerated_non_dummy_stages, enumerated_non_dummy_stages[1:] + [(None, None)]
    ):
        s = ReplayStage(stage=i + 1, score=current_stage.score)
        if next_stage is not None:
            s.power = next_stage.power
            s.lives = next_stage.lives
            s.bombs = next_stage.bombs
            s.th06_rank = next_stage.rank

        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and rep_raw[7] != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH06,
        shot=shots[rep_raw[6]],
        difficulty=rep_raw[7],
        score=replay.file_header.score,
        timestamp=time.strptime(replay.file_header.date, "%m/%d/%y"),
        name=replay.file_header.name.replace("\x00", ""),
        slowdown=replay.file_header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
        version="1.03",
    )

    return r


def _Parse06nc(rep_raw, parser=th06nc.Th06nc):
    cryptdata = bytearray(rep_raw[0x13:])
    key = rep_raw[0x12]
    td.decrypt06(cryptdata, key)
    replay = parser.from_bytes(cryptdata)

    if isinstance(replay, th06nc_108.Th06nc108):
        header = replay.file_header
        version = f"{header.version_main}.{header.version_sub:02d}"
    else:
        version = "1.07"

    shots = ["ReimuA", "ReimuB", "MarisaA", "MarisaB"]

    rep_stages = []

    r_type = game_ids.ReplayTypes.FULL_GAME
    if rep_raw[6] == 1:
        r_type = game_ids.ReplayTypes.NC_CHALLENGE
    elif rep_raw[6] == 3:
        r_type = game_ids.ReplayTypes.SPELL_PRACTICE

    if r_type == game_ids.ReplayTypes.SPELL_PRACTICE:
        #   spell practice, so stage info isn't necessary
        return ReplayInfo(
            game=game_ids.GameIDs.TH06NC,
            shot=shots[rep_raw[7]],
            difficulty=5,
            score=replay.file_header.score,
            timestamp=time.strptime(replay.file_header.date, "%m/%d/%y"),
            name=replay.file_header.name.replace("\x00", ""),
            slowdown=replay.file_header.slowdown,
            replay_type=r_type,
            version=version,
            spell_card_id=rep_raw[8],
        )

    enumerated_non_dummy_stages = [
        (i, _pointer.body)
        for i, _pointer in enumerate(replay.file_header.stage_offsets)
        if _pointer.body
    ]
    # TH06 stores stage data values from the start of the stage but score from the end
    for (i, current_stage), (j, next_stage) in zip(
        enumerated_non_dummy_stages, enumerated_non_dummy_stages[1:] + [(None, None)]
    ):
        s = ReplayStage(stage=i + 1, score=current_stage.score)

        if next_stage is not None:
            s.power = next_stage.power
            if r_type == game_ids.ReplayTypes.NC_CHALLENGE:
                s.misses = next_stage.misses
            else:
                s.lives = next_stage.lives
                s.bombs = next_stage.bombs

        rep_stages.append(s)

    if len(rep_stages) == 1 and rep_raw[8] != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH06NC,
        shot=shots[rep_raw[7]],
        difficulty=rep_raw[8],
        score=replay.file_header.score,
        timestamp=time.strptime(replay.file_header.date, "%m/%d/%y"),
        name=replay.file_header.name.replace("\x00", ""),
        slowdown=replay.file_header.slowdown,
        replay_type=r_type,
        version=version,
        stages=rep_stages,
    )

    return r


def _Parse07(rep_raw):
    comp_data = bytearray(rep_raw[16:])
    td.decrypt06(comp_data, rep_raw[13])
    #   please don't ask what is going on here
    #   0x54 - 16 = 68

    comp_size = int.from_bytes(comp_data[4:8], byteorder="little")
    replay = th07.Th07.from_bytes(
        bytearray(rep_raw[0:16])
        + comp_data[0:68]
        + td.unlzss(comp_data[68 : 68 + comp_size])
    )

    shots = ["ReimuA", "ReimuB", "MarisaA", "MarisaB", "SakuyaA", "SakuyaB"]

    rep_stages = []

    enumerated_non_dummy_stages = [
        (i, _pointer.body)
        for i, _pointer in enumerate(replay.file_header.stage_offsets)
        if _pointer.body
    ]

    def is_phantasm(difficulty_code: int) -> bool:
        return difficulty_code == 5

    # TH07 stores stage data values from the start of the stage but score from the end
    for (i, current_stage), (j, next_stage) in zip(
        enumerated_non_dummy_stages, enumerated_non_dummy_stages[1:] + [(None, None)]
    ):
        s = ReplayStage(
            stage=i + 2 if is_phantasm(replay.header.difficulty) else i + 1,
            score=current_stage.score * 10,
        )
        if next_stage is not None:
            s.power = next_stage.power
            s.piv = next_stage.piv
            s.lives = next_stage.lives
            s.bombs = next_stage.bombs
            s.graze = next_stage.graze
            s.point_items = next_stage.point_items
            s.th07_cherry = next_stage.cherry
            s.th07_cherrymax = next_stage.cherrymax

        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty not in [4, 5]:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    # Touhou 7 does not store the year of the replay, but datetimes requires one.
    # Therefore we set one. It must be a leap year in order for Feb 29 to be valid.
    arbitrary_leap_year = 1904
    timestamp = time.strptime(f"{replay.header.date}/{arbitrary_leap_year}", "%m/%d/%Y")

    r = ReplayInfo(
        game=game_ids.GameIDs.TH07,
        shot=shots[replay.header.shot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=timestamp,
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse08(rep_raw):
    comp_data_size = int.from_bytes(rep_raw[12:16], byteorder="little") - 24
    comp_data = bytearray(rep_raw[24:comp_data_size])

    #   read the userdata section to use the date for later
    #   th08_userdata is a modified version of thmodern adapted to ZUN's early userdata format
    user = th08_userdata.Th08Userdata.from_bytes(rep_raw)

    td.decrypt06(comp_data, rep_raw[21])
    #   basically copied from _Parse07()
    #   0x68 (104) - 24 = 80
    replay = th08.Th08.from_bytes(
        bytearray(rep_raw[0:24]) + comp_data[0:80] + td.unlzss(comp_data[80:])
    )

    shots = [
        "Reimu & Yukari",
        "Marisa & Alice",
        "Sakuya & Remilia",
        "Youmu & Yuyuko",
        "Reimu",
        "Yukari",
        "Marisa",
        "Alice",
        "Sakuya",
        "Remilia",
        "Youmu",
        "Yuyuko",
    ]

    rep_stages = []

    if replay.header.spell_card_id != 65535:  # FF FF
        #   spell practice, so stage info isn't necessary
        return ReplayInfo(
            game=game_ids.GameIDs.TH08,
            shot=shots[replay.header.shot],
            difficulty=replay.header.difficulty,
            score=replay.header.score * 10,
            timestamp=time.strptime(user.userdata.date.value, "%Y/%m/%d %H:%M:%S"),
            name=replay.header.name.replace("\x00", ""),
            slowdown=replay.header.slowdown,
            replay_type=game_ids.ReplayTypes.SPELL_PRACTICE,
            spell_card_id=replay.header.spell_card_id,
        )

    #   else full run

    # TH08 stores stage data values from the start of the stage but score from the end
    route = None

    enumerated_non_dummy_stages = [
        (i, _pointer.body)
        for i, _pointer in enumerate(replay.file_header.stage_offsets)
        if _pointer.body
    ]

    for (i, current_stage), (j, next_stage) in zip(
        enumerated_non_dummy_stages, enumerated_non_dummy_stages[1:] + [(None, None)]
    ):
        s = ReplayStage(
            stage=i + 1,
            score=current_stage.score * 10,
        )
        if next_stage is not None:
            s.power = next_stage.power
            s.piv = next_stage.piv
            s.lives = next_stage.lives
            s.bombs = next_stage.bombs
            s.graze = next_stage.graze
            s.point_items = next_stage.point_items

        if i == 6:
            route = "Final A"
        elif i == 7:
            route = "Final B"

        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH08,
        shot=shots[replay.header.shot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=time.strptime(user.userdata.date.value, "%Y/%m/%d %H:%M:%S"),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        route=route,
        stages=rep_stages,
    )

    return r


def _Parse09(rep_raw):
    comp_data_size = int.from_bytes(rep_raw[12:16], byteorder="little") - 24
    comp_data = bytearray(rep_raw[24:comp_data_size])
    td.decrypt06(comp_data, rep_raw[21])
    #   0xc0 (192) - 24 = 168
    replay = th09.Th09.from_bytes(
        bytearray(rep_raw[0:24]) + comp_data[0:168] + td.unlzss(comp_data[168:])
    )
    stage_pointers = replay.file_header.stage_offsets
    shots = [
        "Reimu",
        "Marisa",
        "Sakuya",
        "Youmu",
        "Reisen",
        "Cirno",
        "Lyrica",
        "Mystia",
        "Tewi",
        "Yuuka",
        "Aya",
        "Medicine",
        "Komachi",
        "Eiki",
        "Merlin",
        "Lunasa",
    ]

    rep_stages = []
    r_score = 0
    r_shot = "Bug shot"
    r_type = game_ids.ReplayTypes.FULL_GAME

    highest_stage = 0
    if not stage_pointers[9].body:
        #  story mode
        #  collect start-of-stage data
        for i in range(9):
            if stage_pointers[i].body:
                #   real stage
                p1 = stage_pointers[i].body
                p2 = stage_pointers[i + 10].body

                s = ReplayStage()
                s.stage = i + 1
                s.score = p1.score * 10
                s.lives = p1.lives

                s.th09_p1_cpu = False
                s.th09_p2_cpu = True
                s.th09_p2_shot = shots[p2.shot]
                s.th09_p2_score = p2.score * 10

                highest_stage = i
                rep_stages.append(s)

            #  fill in replayinfo
            p1 = stage_pointers[highest_stage].body
            r_shot = shots[p1.shot]
            r_score = p1.score * 10

        #  adjust stage data to be end-of-stage by shuffling them down from the next stage
        for i in range(len(rep_stages)):
            if i < len(rep_stages) - 1:
                stage = rep_stages[i]
                next_stage = rep_stages[i + 1]

                stage.score = next_stage.score
                stage.lives = next_stage.lives
                stage.th09_p2_score = next_stage.th09_p2_score
            else:
                stage = rep_stages[i]
                stage.score = None
                stage.lives = None
                stage.th09_p2_score = None

    else:
        #   vs mode
        p1 = stage_pointers[9].body
        p2 = stage_pointers[19].body

        r_shot = shots[p1.shot]
        r_score = p1.score * 10

        s = ReplayStage()
        s.stage = 1
        s.score = p1.score * 10
        s.th09_p1_cpu = p1.ai
        s.th09_p2_cpu = p2.ai
        s.th09_p2_shot = shots[p2.shot]
        s.th09_p2_score = p2.score * 10

        if s.th09_p1_cpu is False and s.th09_p2_cpu is False:
            r_type = game_ids.ReplayTypes.PVP  # mark pvp replays as such
        else:
            r_type = (
                game_ids.ReplayTypes.STAGE_PRACTICE
            )  # treat any "pvp" replay with an ai in it as stage practice

        rep_stages.append(s)

    r = ReplayInfo(
        game=game_ids.GameIDs.TH09,
        shot=r_shot,
        difficulty=replay.header.difficulty,
        score=r_score,
        timestamp=time.strptime(replay.header.date, "%y/%m/%d"),
        name=replay.header.name.replace("\x00", ""),
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse095(rep_raw):
    encrypted_replay = th095_encrypted.Th095Encrypted.from_bytes(rep_raw)

    if encrypted_replay.userdata.level.value == "EX":
        spell_level = 11
    else:
        spell_level = int(encrypted_replay.userdata.level.value)
    spell_scene = int(encrypted_replay.userdata.scene.value)

    scene_count_per_level = {
        1: 6,
        2: 6,
        3: 8,
        4: 9,
        5: 8,
        6: 8,
        7: 8,
        8: 8,
        9: 8,
        10: 8,
        11: 8,
    }
    if spell_level not in scene_count_per_level:
        raise BadReplayError("Invalid spell level in replay")
    if spell_scene < 1 or spell_scene > scene_count_per_level[spell_level]:
        raise BadReplayError("Invalid spell scene in replay")

    return ReplayInfo(
        game=game_ids.GameIDs.TH095,
        shot="Aya",
        score=int(encrypted_replay.userdata.score.value),
        timestamp=time.strptime(encrypted_replay.userdata.date.value, "%y/%m/%d %H:%M"),
        name=encrypted_replay.userdata.username.value,
        replay_type=game_ids.ReplayTypes.SCENE_GAME,
        scene_game_level=spell_level,
        scene_game_scene=spell_scene,
        slowdown=float(encrypted_replay.userdata.slowdown.value),
    )


def _Parse10(rep_raw):
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0xAA, 0xE1)
    td.decrypt(comp_data, 0x80, 0x3D, 0x7A)
    replay = th10.Th10.from_bytes(td.unlzss(comp_data))

    shots = ["ReimuA", "ReimuB", "ReimuC", "MarisaA", "MarisaB", "MarisaC"]

    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.power = next_stage_start_data.power
            s.piv = next_stage_start_data.piv * 10
            s.lives = next_stage_start_data.lives
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH10,
        shot=shots[replay.header.shot * 3 + replay.header.subshot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse11(rep_raw):
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x800, 0xAA, 0xE1)
    td.decrypt(comp_data, 0x40, 0x3D, 0x7A)
    replay = th11.Th11.from_bytes(td.unlzss(comp_data))

    shots = ["ReimuA", "ReimuB", "ReimuC", "MarisaA", "MarisaB", "MarisaC"]

    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.power = next_stage_start_data.power
            s.piv = next_stage_start_data.piv
            s.lives = next_stage_start_data.lives
            s.life_pieces = next_stage_start_data.life_pieces
            s.graze = next_stage_start_data.graze
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH11,
        shot=shots[replay.header.shot * 3 + replay.header.subshot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse12(rep_raw):
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x800, 0x5E, 0xE1)
    td.decrypt(comp_data, 0x40, 0x7D, 0x3A)
    replay = th12.Th12.from_bytes(td.unlzss(comp_data))

    shots = ["ReimuA", "ReimuB", "MarisaA", "MarisaB", "SanaeA", "SanaeB"]

    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.power = next_stage_start_data.power
            s.piv = convert_stored_PIV_to_displayed(
                game_ids.GameIDs.TH12, next_stage_start_data.piv
            )
            s.lives = next_stage_start_data.lives
            s.life_pieces = next_stage_start_data.life_pieces
            #   fix zun fuckery
            if s.life_pieces > 0:
                s.life_pieces -= 1
            s.bombs = next_stage_start_data.bombs
            # For some reason, bomb_pieces ends up being twice its original value.
            s.bomb_pieces = next_stage_start_data.bomb_pieces / 2
            s.graze = next_stage_start_data.graze
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH12,
        shot=shots[replay.header.shot * 2 + replay.header.subshot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse125(rep_raw):
    encrypted_replay = th125_encrypted.Th125Encrypted.from_bytes(rep_raw)

    shot = encrypted_replay.userdata.shot.value.rstrip()
    if shot not in ["Aya", "Hatate"]:
        raise BadReplayError("Invalid shot name")

    if encrypted_replay.userdata.level_scene.level == "EX":
        spell_level = 13
    elif encrypted_replay.userdata.level_scene.level == "SP":
        spell_level = 14
    else:
        spell_level = int(encrypted_replay.userdata.level_scene.level)
    spell_scene = int(encrypted_replay.userdata.level_scene.scene)

    scene_count_per_level = {
        1: 6,
        2: 6,
        3: 8,
        4: 7,
        5: 8,
        6: 8,
        7: 7,
        8: 8,
        9: 8,
        10: 8,
        11: 8,
        12: 8,
        13: 9,
        14: 9,
    }
    if spell_level not in scene_count_per_level:
        raise BadReplayError("Invalid spell level in replay")
    if spell_scene < 1 or spell_scene > scene_count_per_level[spell_level]:
        raise BadReplayError("Invalid spell scene in replay")

    return ReplayInfo(
        game=game_ids.GameIDs.TH125,
        shot=shot,
        score=int(encrypted_replay.userdata.score.value),
        timestamp=time.strptime(encrypted_replay.userdata.date.value, "%y/%m/%d %H:%M"),
        name=encrypted_replay.userdata.username.value,
        replay_type=game_ids.ReplayTypes.SCENE_GAME,
        scene_game_level=spell_level,
        scene_game_scene=spell_scene,
        slowdown=float(encrypted_replay.userdata.slowdown.value),
    )


def _Parse128(rep_raw):
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x800, 0x5E, 0xE7)
    td.decrypt(comp_data, 0x80, 0x7D, 0x36)
    replay = th128.Th128.from_bytes(td.unlzss(comp_data))

    routes = [
        "A-1",
        "A-2",
        "B-1",
        "B-2",
        "C-1",
        "C-2",
    ]

    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.graze = next_stage_start_data.graze
            s.th128_motivation = next_stage_start_data.motivation
            s.th128_perfect_freeze = next_stage_start_data.perfect_freeze
            s.th128_frozen_area = next_stage_start_data.frozen_area
        else:
            s.score = replay.header.score * 10
        rep_stages.append(s)

    return ReplayInfo(
        game=game_ids.GameIDs.TH128,
        route=routes[replay.header.route] if replay.header.route != 6 else None,
        shot="Cirno",
        replay_type=game_ids.ReplayTypes.FULL_GAME,
        name=replay.header.name.replace("\x00", ""),
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        score=replay.header.score * 10,
        slowdown=replay.header.slowdown,
        difficulty=replay.header.difficulty,
        stages=rep_stages,
    )


def _Parse13(rep_raw):
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0x5C, 0xE1)
    td.decrypt(comp_data, 0x100, 0x7D, 0x3A)
    replay = th13.Th13.from_bytes(td.unlzss(comp_data))

    shots = ["Reimu", "Marisa", "Sanae", "Youmu"]

    rep_stages = []

    if replay.header.spell_practice_id != 0xFFFFFFFF:
        return ReplayInfo(
            game=game_ids.GameIDs.TH13,
            shot=shots[replay.header.shot],
            difficulty=replay.header.difficulty,
            score=replay.header.score * 10,
            timestamp=datetime.datetime.fromtimestamp(
                replay.header.timestamp, tz=datetime.timezone.utc
            ),
            name=replay.header.name.replace("\x00", ""),
            slowdown=replay.header.slowdown,
            replay_type=game_ids.ReplayTypes.SPELL_PRACTICE,
            spell_card_id=replay.header.spell_practice_id,
        )

    # TH13 stores stage data values from the start of the stage but score from the end
    for current_stage, next_stage in zip(replay.stages, replay.stages[1:] + [None]):
        s = ReplayStage(stage=current_stage.stage_num, score=replay.header.score * 10)
        if next_stage is not None:
            s.score = next_stage.score * 10
            s.power = next_stage.power
            # piv is stored with extra precision, we trunctate the value to what is shown ingame
            s.piv = convert_stored_PIV_to_displayed(
                game_ids.GameIDs.TH13, next_stage.piv
            )
            s.lives = next_stage.lives
            s.life_pieces = next_stage.life_pieces
            s.bombs = next_stage.bombs
            s.bomb_pieces = next_stage.bomb_pieces
            s.graze = next_stage.graze
            s.th13_trance = next_stage.trance
            s.extends = next_stage.extends
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH13,
        shot=shots[replay.header.shot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse14(rep_raw):
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0x5C, 0xE1)
    td.decrypt(comp_data, 0x100, 0x7D, 0x3A)
    replay = th14.Th14.from_bytes(td.unlzss(comp_data))

    shots = ["ReimuA", "ReimuB", "MarisaA", "MarisaB", "SakuyaA", "SakuyaB"]
    rep_stages = []

    if replay.header.spell_practice_id != 0xFFFFFFFF:
        return ReplayInfo(
            game=game_ids.GameIDs.TH14,
            shot=shots[replay.header.shot * 2 + replay.header.subshot],
            difficulty=replay.header.difficulty,
            score=replay.header.score * 10,
            timestamp=datetime.datetime.fromtimestamp(
                replay.header.timestamp, tz=datetime.timezone.utc
            ),
            name=replay.header.name.replace("\x00", ""),
            slowdown=replay.header.slowdown,
            replay_type=game_ids.ReplayTypes.SPELL_PRACTICE,
            spell_card_id=replay.header.spell_practice_id,
        )

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.power = next_stage_start_data.power
            s.piv = convert_stored_PIV_to_displayed(
                game_ids.GameIDs.TH14, next_stage_start_data.piv
            )
            s.lives = next_stage_start_data.lives
            s.life_pieces = next_stage_start_data.life_pieces
            s.bombs = next_stage_start_data.bombs
            s.bomb_pieces = next_stage_start_data.bomb_pieces
            s.graze = next_stage_start_data.graze
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH14,
        shot=shots[replay.header.shot * 2 + replay.header.subshot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse143(rep_raw):
    encrypted_replay = th143_encrypted.Th143Encrypted.from_bytes(rep_raw)

    spell_level = int(encrypted_replay.userdata.level.value)
    spell_scene = int(encrypted_replay.userdata.scene.value)

    scene_count_per_level = {
        1: 6,
        2: 6,
        3: 7,
        4: 7,
        5: 8,
        6: 8,
        7: 8,
        8: 7,
        9: 8,
        10: 10,
    }
    if spell_level not in scene_count_per_level:
        raise BadReplayError("Invalid spell level in replay")
    if spell_scene < 1 or spell_scene > scene_count_per_level[spell_level]:
        raise BadReplayError("Invalid spell scene in replay")

    return ReplayInfo(
        game=game_ids.GameIDs.TH143,
        shot="Seija",
        score=int(encrypted_replay.userdata.score.value),
        timestamp=time.strptime(encrypted_replay.userdata.date.value, "%y/%m/%d %H:%M"),
        name=encrypted_replay.userdata.username.value,
        replay_type=game_ids.ReplayTypes.SCENE_GAME,
        scene_game_level=spell_level,
        scene_game_scene=spell_scene,
        slowdown=float(encrypted_replay.userdata.slowdown.value),
    )


def _Parse15(rep_raw) -> ReplayInfo:
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0x5C, 0xE1)
    td.decrypt(comp_data, 0x100, 0x7D, 0x3A)
    replay = th15.Th15.from_bytes(td.unlzss(comp_data))

    shots = ["Reimu", "Marisa", "Sanae", "Reisen"]
    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.power = next_stage_start_data.power
            s.piv = convert_stored_PIV_to_displayed(
                game_ids.GameIDs.TH15, next_stage_start_data.piv
            )
            s.lives = next_stage_start_data.lives
            s.life_pieces = next_stage_start_data.life_pieces
            s.bombs = next_stage_start_data.bombs
            s.bomb_pieces = next_stage_start_data.bomb_pieces
            s.graze = next_stage_start_data.graze
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH15,
        shot=shots[replay.header.shot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse16(rep_raw) -> ReplayInfo:
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0x5C, 0xE1)
    td.decrypt(comp_data, 0x100, 0x7D, 0x3A)
    replay = th16.Th16.from_bytes(td.unlzss(comp_data))

    def get_shot(shot_id: int, season_id: int) -> str:
        shots = ["Reimu", "Cirno", "Aya", "Marisa"]
        seasons = ["Spring", "Summer", "Autumn", "Winter", ""]
        return shots[shot_id] + seasons[season_id]

    if _is_spell_practice_modern(replay.header):
        return ReplayInfo(
            game=game_ids.GameIDs.TH16,
            shot=get_shot(replay.header.shot, replay.header.season),
            difficulty=replay.header.difficulty,
            score=replay.header.score * 10,
            timestamp=datetime.datetime.fromtimestamp(
                replay.header.timestamp, tz=datetime.timezone.utc
            ),
            name=replay.header.name.replace("\x00", ""),
            slowdown=replay.header.slowdown,
            replay_type=game_ids.ReplayTypes.SPELL_PRACTICE,
            spell_card_id=replay.header.spell_practice_id,
        )

    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.power = next_stage_start_data.power
            s.piv = convert_stored_PIV_to_displayed(
                game_ids.GameIDs.TH16, next_stage_start_data.piv
            )
            s.lives = next_stage_start_data.lives
            s.life_pieces = next_stage_start_data.life_pieces
            s.bombs = next_stage_start_data.bombs
            s.bomb_pieces = next_stage_start_data.bomb_pieces
            s.graze = next_stage_start_data.graze
            s.th16_season_power = next_stage_start_data.season_power
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH16,
        shot=get_shot(replay.header.shot, replay.header.season),
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse17(rep_raw) -> ReplayInfo:
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0x5C, 0xE1)
    td.decrypt(comp_data, 0x100, 0x7D, 0x3A)
    replay = th17.Th17.from_bytes(td.unlzss(comp_data))

    def get_shot(shot_id: int, subshot_id: int) -> str:
        shots = ["Reimu", "Marisa", "Youmu"]
        seasons = ["Wolf", "Otter", "Eagle"]
        return shots[shot_id] + seasons[subshot_id]

    if _is_spell_practice_modern(replay.header):
        return ReplayInfo(
            game=game_ids.GameIDs.TH17,
            shot=get_shot(replay.header.shot, replay.header.subshot),
            difficulty=replay.header.difficulty,
            score=replay.header.score * 10,
            timestamp=datetime.datetime.fromtimestamp(
                replay.header.timestamp, tz=datetime.timezone.utc
            ),
            name=replay.header.name.replace("\x00", ""),
            slowdown=replay.header.slowdown,
            replay_type=game_ids.ReplayTypes.SPELL_PRACTICE,
            spell_card_id=replay.header.spell_practice_id,
        )

    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.power = next_stage_start_data.power
            s.piv = convert_stored_PIV_to_displayed(
                game_ids.GameIDs.TH17, next_stage_start_data.piv
            )
            s.lives = next_stage_start_data.lives
            s.life_pieces = next_stage_start_data.life_pieces
            s.bombs = next_stage_start_data.bombs
            s.bomb_pieces = next_stage_start_data.bomb_pieces
            s.graze = next_stage_start_data.graze
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH17,
        shot=get_shot(replay.header.shot, replay.header.subshot),
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _Parse18(rep_raw) -> ReplayInfo:
    header = th_modern.ThModern.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0x5C, 0xE1)
    td.decrypt(comp_data, 0x100, 0x7D, 0x3A)
    replay = th18.Th18.from_bytes(td.unlzss(comp_data))

    shots = ["Reimu", "Marisa", "Sakuya", "Sanae"]

    if _is_spell_practice_modern(replay.header):
        return ReplayInfo(
            game=game_ids.GameIDs.TH18,
            shot=shots[replay.header.shot],
            difficulty=replay.header.difficulty,
            score=replay.header.score * 10,
            timestamp=datetime.datetime.fromtimestamp(
                replay.header.timestamp, tz=datetime.timezone.utc
            ),
            name=replay.header.name.replace("\x00", ""),
            slowdown=replay.header.slowdown,
            replay_type=game_ids.ReplayTypes.SPELL_PRACTICE,
            spell_card_id=replay.header.spell_practice_id,
        )

    rep_stages = []

    for current_stage, next_stage in zip(replay.stages, replay.stages[1:] + [None]):
        current_stage_end_data = current_stage.stage_data_end
        s = ReplayStage(
            stage=current_stage.stage_num,
            power=current_stage_end_data.power,
            piv=convert_stored_PIV_to_displayed(
                game_ids.GameIDs.TH18, current_stage_end_data.piv
            ),
            lives=current_stage_end_data.lives,
            life_pieces=current_stage_end_data.life_pieces,
            bombs=current_stage_end_data.bombs,
            bomb_pieces=current_stage_end_data.bomb_pieces,
            graze=current_stage_end_data.graze,
        )
        if next_stage is not None:
            # The end-of-stage data does not add the stage's clear bonus.
            # Therefore, we have to use the next stage's data.
            s.score = next_stage.stage_data_start.score * 10
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if len(rep_stages) == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH18,
        shot=shots[replay.header.shot],
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _20SubshotToStone(stone_id: int) -> str:
    return [
        "Red",
        "Red2",
        "Blue",
        "Blue2",
        "Yellow",
        "Yellow2",
        "Green",
        "Green2",
        "Common",
    ][stone_id]


def _Parse20(rep_raw) -> ReplayInfo:
    header = th_modern_20_header.ThModern20Header.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0x5C, 0xE1)
    td.decrypt(comp_data, 0x100, 0x7D, 0x3A)
    decomp = td.unlzss(comp_data)

    replay = th20.Th20.from_bytes(decomp)
    character = ["Reimu", "Marisa"][replay.header.shot]
    stones = tuple(_20SubshotToStone(stone_id) for stone_id in replay.header.stones)
    shot = character + stones[0]

    if _is_spell_practice_modern(replay.header):
        return ReplayInfo(
            game=game_ids.GameIDs.TH20,
            shot=shot,
            equipment=stones,
            difficulty=replay.header.difficulty,
            score=replay.header.score * 10,
            timestamp=datetime.datetime.fromtimestamp(
                replay.header.timestamp, tz=datetime.timezone.utc
            ),
            name=replay.header.name.replace("\x00", ""),
            slowdown=replay.header.slowdown,
            replay_type=game_ids.ReplayTypes.SPELL_PRACTICE,
            spell_card_id=replay.header.spell_practice_id,
        )

    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score * 10
            s.power = next_stage_start_data.power
            s.piv = convert_stored_PIV_to_displayed(
                game_ids.GameIDs.TH20, next_stage_start_data.piv
            )
            s.lives = next_stage_start_data.lives
            s.life_pieces = next_stage_start_data.life_pieces
            s.bombs = next_stage_start_data.bombs
            s.bomb_pieces = next_stage_start_data.bomb_pieces
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score * 10
        rep_stages.append(s)

    r_type = game_ids.ReplayTypes.FULL_GAME
    if replay.header.stage_count == 1 and replay.header.difficulty != 4:
        r_type = game_ids.ReplayTypes.STAGE_PRACTICE

    r = ReplayInfo(
        game=game_ids.GameIDs.TH20,
        shot=shot,
        equipment=stones,
        difficulty=replay.header.difficulty,
        score=replay.header.score * 10,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=r_type,
        stages=rep_stages,
    )

    return r


def _ParseAlco(rep_raw) -> ReplayInfo:
    header = alco_userdata.AlcoUserdata.from_bytes(rep_raw)
    comp_data = bytearray(header.main.comp_data)

    td.decrypt(comp_data, 0x400, 0xAA, 0xE1)
    td.decrypt(comp_data, 0x80, 0x3D, 0x7A)
    replay = alco.Alco.from_bytes(td.unlzss(comp_data))

    rep_stages = []

    for current_stage_start_data, next_stage_start_data in zip(
        replay.stages, replay.stages[1:] + [None]
    ):
        s = ReplayStage(
            stage=current_stage_start_data.stage_num,
        )
        if next_stage_start_data is not None:
            s.score = next_stage_start_data.score
        else:
            # no next stage means this is the last stage, so use the final run score
            s.score = replay.header.score
        rep_stages.append(s)

    r = ReplayInfo(
        game=game_ids.GameIDs.ALCO,
        shot="Isami",
        score=replay.header.score,
        timestamp=datetime.datetime.fromtimestamp(
            replay.header.timestamp, tz=datetime.timezone.utc
        ),
        name=replay.header.name.replace("\x00", ""),
        slowdown=replay.header.slowdown,
        replay_type=game_ids.ReplayTypes.FULL_GAME,
        stages=rep_stages,
    )

    return r


def _DetermineTH13orTH14(replay):
    # thank you ZUN
    # yes, one of the only indications of which game a replay is from here is from a USERDATA string
    header = th_modern.ThModern.from_bytes(replay)
    # royalflare corrupts some of the userdata, and since the userdata is the only way to determine between TH13 and TH14
    # we have to just keep finding new replays with fucked strings and adding them to these checks
    if header.userdata.user_desc[4] in [0x90, 0xC9]:
        # the shift-jis character is 廟
        return _Parse13(replay)
    elif header.userdata.user_desc[4] in [0x8B, 0xBB]:
        # the shift-jis character is 城
        return _Parse14(replay)
    # if its not either of the two above, then I don't know
    raise ValueError()


def _DetermineTH06version(replay):
    # Both EoSD Classic (steam) and EoSD New Classic reuse the game code
    # but have slightly different file structures, and thus need to be parsed separately
    if replay[4] == 0x02:
        return _Parse06(replay)
    elif replay[4] == 0x03:
        return _Parse06c(replay)
    elif replay[4] in {0x0F}:
        return _Parse06nc(replay)
    elif int.from_bytes(replay[4:6], "little") == 0x0200:
        return _Parse06nc(replay, th06nc_108.Th06nc108)
    raise ValueError()


def _is_spell_practice_modern(replay_header) -> bool:
    return replay_header.spell_practice_id != 0xFFFFFFFF


def Parse(replay) -> ReplayInfo:
    """Parse a replay file."""

    # If replay is a memoryview, cast it to bytes.
    if isinstance(replay, memoryview):
        replay = bytes(replay)

    gamecode = replay[:4]

    try:
        if gamecode == b"T6RP":
            return _DetermineTH06version(replay)
        elif gamecode == b"T7RP":
            return _Parse07(replay)
        elif gamecode == b"T8RP":
            return _Parse08(replay)
        elif gamecode == b"T9RP":
            return _Parse09(replay)
        elif gamecode == b"t95r":
            return _Parse095(replay)
        elif gamecode == b"t10r":
            return _Parse10(replay)
        elif gamecode == b"t11r":
            return _Parse11(replay)
        elif gamecode == b"t12r":
            return _Parse12(replay)
        elif gamecode == b"t125":
            return _Parse125(replay)
        elif gamecode == b"t13r":
            # ZUN was drunk and did not change the gamecode for TH14, so this is now used for two games
            # and thus we have to do fuckery to find which one it is
            # fun fact: the games themselves don't test this so if you rename the file you can crash them
            return _DetermineTH13orTH14(replay)
        elif gamecode == b"t143":
            return _Parse143(replay)
        elif gamecode == b"t15r":
            return _Parse15(replay)
        elif gamecode == b"t16r":
            return _Parse16(replay)
        elif gamecode == b"t17r":
            return _Parse17(replay)
        elif gamecode == b"t18r":
            return _Parse18(replay)
        elif gamecode == b"t20r":
            return _Parse20(replay)
        elif gamecode == b"128r":
            return _Parse128(replay)
        elif gamecode == b"al1r":
            return _ParseAlco(replay)
        else:
            logging.warning("Failed to comprehend gamecode %s", str(gamecode))
            raise UnsupportedGameError("This game is unsupported.")
    except (ValueError, IndexError, EOFError, KaitaiStructError):
        raise BadReplayError("This replay is corrupted or otherwise malformed")
