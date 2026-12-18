import datetime
import unittest

from replays.lib import time
from replays.testing import test_replays
from replays import replay_parsing
from replays import game_fields
from replays import game_ids
from replays.replay_parsing import ReplayInfo


def ParseTestReplay(filename: str) -> ReplayInfo:
    return replay_parsing.Parse(test_replays.GetRaw(filename))


class Th06ReplayTestCase(unittest.TestCase):
    def testHard1cc(self):
        r = ParseTestReplay("th6_hard_1cc")
        self.assertEqual(r.game, "th06")
        self.assertEqual(r.difficulty, 2)
        self.assertEqual(r.shot, "ReimuA")
        self.assertEqual(r.score, 92245410)
        self.assertEqual(r.name, "nrook   ")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)
        self.assertAlmostEqual(r.slowdown, 0.0246, 4)

        stage_1 = r.stages[0]
        self.assertEqual(stage_1.stage, 1)
        self.assertEqual(stage_1.score, 5204570)
        self.assertEqual(stage_1.lives, 2)
        self.assertEqual(stage_1.th06_rank, 26)

        stage_6 = r.stages[5]
        self.assertEqual(stage_6.stage, 6)
        self.assertEqual(stage_6.score, 92245410)
        self.assertEqual(stage_6.power, None)
        self.assertEqual(stage_6.lives, None)
        self.assertEqual(stage_6.bombs, None)
        self.assertEqual(stage_6.th06_rank, None)

        # 6 stages (Hard 1cc)
        # Final score is 92245410
        # Final resources are 0 lives, 2 bombs

    def testExtra(self):
        r = ParseTestReplay("th6_extra")
        self.assertEqual(r.game, "th06")
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.shot, "MarisaA")
        self.assertEqual(r.score, 181144360)
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)

        stage_extra = r.stages[0]
        self.assertEqual(stage_extra.stage, 7)
        self.assertEqual(stage_extra.score, 181144360)
        self.assertEqual(stage_extra.power, None)
        self.assertEqual(stage_extra.lives, None)
        self.assertEqual(stage_extra.bombs, None)
        self.assertEqual(stage_extra.th06_rank, None)


class Th07ReplayTestCase(unittest.TestCase):
    def testLunatic(self):
        r = ParseTestReplay("th7_lunatic")
        self.assertEqual(r.game, "th07")
        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.shot, "SakuyaB")
        self.assertEqual(r.score, 702864100)
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertAlmostEqual(r.slowdown, 0.094, 3)

    def testStages(self):
        r = ParseTestReplay("th7_lunatic")

        self.assertEqual(len(r.stages), 6)
        self.assertEqual(r.replay_type, 1)
        stage_2 = r.stages[1]
        self.assertEqual(stage_2.stage, 2)
        self.assertEqual(stage_2.score, 68342530)
        self.assertEqual(stage_2.piv, 343790)
        self.assertEqual(stage_2.graze, 868)
        self.assertEqual(stage_2.power, 128)
        self.assertEqual(stage_2.lives, 3)
        self.assertEqual(stage_2.bombs, 4)
        self.assertIsNone(stage_2.th06_rank)
        self.assertEqual(stage_2.th07_cherry, 8400)
        self.assertEqual(stage_2.th07_cherrymax, 345160)

    def testAdditionalData(self):
        ParseTestReplay("th7_additional_data")

    def testExtra(self):
        r = ParseTestReplay("th7_extra")

        stage_ex = r.stages[0]
        self.assertEqual(stage_ex.stage, 7)
        self.assertEqual(game_fields.GetFormatStage(r.game, stage_ex.stage), "Extra")

    def testPhantasm(self):
        r = ParseTestReplay("th7_phantasm")

        stage_ph = r.stages[0]
        self.assertEqual(stage_ph.stage, 8)
        self.assertEqual(game_fields.GetFormatStage(r.game, stage_ph.stage), "Phantasm")

    def testFeb29(self):
        ParseTestReplay("th7_feb_29")


class Th08ReplayTestCase(unittest.TestCase):
    def testNormal(self):
        r = ParseTestReplay("th8_normal")

        self.assertEqual(len(r.stages), 6)
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertEqual(r.shot, "Yukari")
        self.assertEqual(r.score, 1240093320)
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.slowdown, 0.0)
        self.assertEqual(
            r.timestamp, time.strptime("2018/05/25 21:47:26", "%Y/%m/%d %H:%M:%S")
        )

        stage_1 = r.stages[0]
        self.assertEqual(stage_1.stage, 1)
        self.assertEqual(stage_1.score, 37008330)
        self.assertEqual(stage_1.power, 113)
        self.assertEqual(stage_1.point_items, 58)
        self.assertEqual(stage_1.lives, 2)
        self.assertEqual(stage_1.th07_cherry, None)
        self.assertEqual(stage_1.th07_cherrymax, None)

        stage_4B = r.stages[3]
        self.assertEqual(stage_4B.stage, 5)
        self.assertEqual(game_fields.GetFormatStage(r.game, stage_4B.stage), "4B")
        stage_6B = r.stages[5]
        self.assertEqual(stage_6B.stage, 8)
        self.assertEqual(game_fields.GetFormatStage(r.game, stage_6B.stage), "6B")

    def testExtra(self):
        r = ParseTestReplay("th8_extra")

        self.assertEqual(len(r.stages), 1)
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertEqual(r.shot, "Marisa & Alice")
        self.assertEqual(r.score, 1213587810)

        self.assertEqual(r.stages[0].score, 1213587810)
        self.assertEqual(r.stages[0].piv, None)
        self.assertEqual(r.replay_type, 1)

        self.assertEqual(game_fields.GetFormatStage(r.game, r.stages[0].stage), "Extra")

    def testLzss(self):
        ParseTestReplay("th8_lzss")

    def testSpellPractice(self):
        r = ParseTestReplay("th8_spell_practice")
        self.assertEqual(len(r.stages), 0)
        self.assertEqual(r.spell_card_id, 215)
        self.assertEqual(r.spell_card_id_format, 216)
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)

        r = ParseTestReplay("th8_spell_practice_2")
        self.assertEqual(r.spell_card_id, 34)
        self.assertEqual(r.spell_card_id_format, 35)
        self.assertEqual(r.difficulty, 2)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)

    def testUnpatched_game(self):
        ParseTestReplay("th8_unpatched_game")


class Th09ReplayTestCase(unittest.TestCase):
    def testLunatic(self):
        r = ParseTestReplay("th9_lunatic")

        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.shot, "Reimu")
        self.assertEqual(r.score, 49348230)
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)

        stage_9 = r.stages[8]
        self.assertEqual(stage_9.stage, 9)
        self.assertEqual(stage_9.score, None)
        self.assertEqual(stage_9.lives, None)
        self.assertEqual(stage_9.th09_p2_cpu, True)
        self.assertEqual(stage_9.th09_p2_shot, "Eiki")
        self.assertEqual(stage_9.th09_p2_score, None)

    def testPVP(self):
        r = ParseTestReplay("th9_pvp")

        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.shot, "Yuuka")
        self.assertEqual(r.score, 0)
        self.assertEqual(r.name, "17:49:20")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.PVP)

        s = r.stages[0]

        self.assertEqual(s.score, 0)
        self.assertEqual(s.th09_p1_cpu, False)
        self.assertEqual(s.th09_p2_cpu, False)
        self.assertEqual(s.th09_p2_shot, "Lunasa")
        self.assertEqual(s.th09_p2_score, 0)


class Th095ReplayTestCase(unittest.TestCase):
    def testOne(self):
        r = ParseTestReplay("th95_3-1")
        self.assertEqual(r.game, "th095")
        self.assertEqual(r.score, 132030)
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2024, 4, 27, 16, 42, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.scene_game_level, 3)
        self.assertEqual(r.scene_game_scene, 1)
        self.assertEqual(r.name, "nrook3.1")
        self.assertEqual(r.slowdown, 0.00)

    def testTwo(self):
        r = ParseTestReplay("th95_2-5")
        self.assertEqual(r.game, "th095")
        self.assertEqual(r.score, 128830)
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2024, 4, 27, 19, 54, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.scene_game_level, 2)
        self.assertEqual(r.scene_game_scene, 5)
        self.assertEqual(r.name, "nrook   ")
        self.assertEqual(r.slowdown, 0.00)

    def testLevelEx(self):
        r = ParseTestReplay("th95_Ex-2")
        self.assertEqual(r.game, "th095")
        self.assertEqual(r.score, 351290)
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2020, 6, 18, 12, 49, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.scene_game_level, 11)
        self.assertEqual(r.scene_game_scene, 2)
        self.assertEqual(r.name, "WEF     ")
        self.assertEqual(r.slowdown, 0.00)


class Th10ReplayTestCase(unittest.TestCase):
    def testNormal(self):
        r = ParseTestReplay("th10_normal")
        self.assertEqual(r.game, "th10")
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.shot, "ReimuB")
        self.assertEqual(r.score, 294127890)
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2018, 2, 19, 9, 44, 21, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.stages[1].piv, 159660)
        self.assertEqual(r.slowdown, 0.0)
        self.assertEqual(r.stages[1].stage, 2)

    def testNull(self):
        with self.assertRaises(replay_parsing.BadReplayError):
            ParseTestReplay("th10_null")

    def testSmall(self):
        with self.assertRaises(replay_parsing.BadReplayError):
            ParseTestReplay("th10_small")

    def testStagePractice(self):
        r = ParseTestReplay("th10_stage_practice")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.STAGE_PRACTICE)

    def testMarisa(self):
        r = ParseTestReplay("th10_marisa")
        self.assertEqual(r.shot, "MarisaC")


class Th11ReplayTestCase(unittest.TestCase):
    def testNormal(self):
        r = ParseTestReplay("th11_normal")
        self.assertEqual(r.game, "th11")
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.score, 210042730)
        self.assertEqual(r.shot, "ReimuB")
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)
        self.assertEqual(r.slowdown, 0.0)

        stage5 = r.stages[4]
        self.assertEqual(stage5.stage, 5)
        self.assertEqual(stage5.score, 92478530)
        self.assertEqual(stage5.power, 63)
        self.assertEqual(stage5.piv, 50040)
        self.assertEqual(stage5.lives, 5)
        self.assertEqual(stage5.life_pieces, 2)
        self.assertEqual(stage5.graze, 2820)

    def testSubshot(self):
        r = ParseTestReplay("th11_marisa")
        self.assertEqual(r.shot, "MarisaB")

    def testSmallFile(self):
        ParseTestReplay("th11_small_file")

    def testRoyalflare(self):
        ParseTestReplay("th11_royalflare")


class Th12ReplayTestCase(unittest.TestCase):
    def testNormal(self):
        r = ParseTestReplay("th12_normal")
        self.assertEqual(r.game, "th12")
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.score, 168919360)
        self.assertEqual(r.shot, "ReimuB")
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)
        self.assertEqual(r.slowdown, 0.0)

        stage4end = r.stages[3]
        self.assertEqual(stage4end.stage, 4)
        self.assertEqual(stage4end.score, 94202540)
        self.assertEqual(stage4end.piv, 13100)
        self.assertEqual(stage4end.life_pieces, 3)
        self.assertEqual(game_fields.GetFormatPower("th12", stage4end.power), "4.00")

    def testExtra(self):
        r = ParseTestReplay("th12_extra")
        self.assertEqual(r.game, "th12")
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.shot, "SanaeB")
        self.assertEqual(r.score, 131238030)

        stage = r.stages[0]
        self.assertEqual(stage.stage, 7)
        self.assertEqual(stage.score, 131238030)
        self.assertIsNone(stage.power)
        self.assertIsNone(stage.piv)
        self.assertIsNone(stage.lives)
        self.assertIsNone(stage.bomb_pieces)

    def testStagePractice(self):
        r = ParseTestReplay("th12_stage_practice")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.STAGE_PRACTICE)


class Th125ReplayTestCase(unittest.TestCase):
    def testLevelNormal(self):
        r = ParseTestReplay("th125_5-7")
        self.assertEqual(r.name, "WEF     ")
        self.assertEqual(r.score, 139652)
        self.assertEqual(r.shot, "Hatate")
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2026, 5, 31, 13, 18, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.scene_game_level, 5)
        self.assertEqual(r.scene_game_scene, 7)
        self.assertEqual(r.slowdown, 0.00)

    def testLevelEx(self):
        r = ParseTestReplay("th125_Ex-2")
        self.assertEqual(r.name, "yc8000  ")
        self.assertEqual(r.score, 79979)
        self.assertEqual(r.shot, "Hatate")
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2026, 5, 31, 13, 11, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.scene_game_level, 13)
        self.assertEqual(r.scene_game_scene, 2)
        self.assertEqual(r.slowdown, 0.00)

    def testLevelSp(self):
        r = ParseTestReplay("th125_Sp-1")
        self.assertEqual(r.name, "NhhYCY  ")
        self.assertEqual(r.score, 28021)
        self.assertEqual(r.shot, "Aya")
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2026, 5, 31, 13, 14, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.scene_game_level, 14)
        self.assertEqual(r.scene_game_scene, 1)
        self.assertEqual(r.slowdown, 0.00)


class Th128ReplayTestCase(unittest.TestCase):
    def testC1(self):
        r = ParseTestReplay("th128_c1")
        self.assertEqual(r.name, "Maribel ")
        self.assertEqual(r.score, 65383670)
        self.assertEqual(r.route, "C-1")
        self.assertEqual(r.difficulty, 3)

        s = r.stages[1]
        self.assertEqual(s.stage, 12)
        self.assertEqual(s.graze, 4160)
        self.assertEqual(s.th128_motivation, 86626)
        self.assertEqual(s.th128_perfect_freeze, 30000)
        self.assertEqual(int(s.th128_frozen_area), 1717)

    def testExtra(self):
        r = ParseTestReplay("th128_extra")
        self.assertEqual(r.name, "KC TAS  ")
        self.assertEqual(r.score, 45749530)
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.route, None)

        s = r.stages[0]
        self.assertEqual(s.score, 45749530)
        self.assertEqual(s.stage, 16)


class Th13ReplayTestCase(unittest.TestCase):
    def testNormal(self):
        r = ParseTestReplay("th13_normal")
        self.assertEqual(r.game, "th13")
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.score, 204149140)
        self.assertEqual(r.shot, "Marisa")
        self.assertEqual(r.name, "AAAAAAAA")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)
        self.assertEqual(r.slowdown, 0.0)

        s1end = r.stages[0]
        self.assertEqual(s1end.stage, 1)
        self.assertEqual(s1end.score, 7387680)
        self.assertEqual(s1end.piv, 11400)
        self.assertEqual(s1end.th13_trance, 600)
        self.assertEqual(s1end.graze, 125)
        self.assertEqual(game_fields.GetFormatPower("th13", s1end.power), "2.75")

        s6 = r.stages[5]
        self.assertEqual(s6.stage, 6)
        self.assertEqual(s6.score, 204149140)
        self.assertIsNone(s6.piv)
        self.assertIsNone(s6.graze)
        self.assertIsNone(s6.power)
        self.assertIsNone(s6.th13_trance)

    def testRoyalflareCorrupted(self):
        r = ParseTestReplay("th13_royalflare")
        self.assertEqual(r.game, "th13")

    def testOverdrive(self):
        r = ParseTestReplay("th13_overdrive")
        self.assertEqual(r.game, "th13")
        self.assertEqual(r.difficulty, 5)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)
        self.assertEqual(len(r.stages), 0)

    def testExtra(self):
        r = ParseTestReplay("th13_extra")
        self.assertEqual(r.difficulty, 4)
        s = r.stages[0]
        self.assertIsNone(s.piv)
        self.assertIsNone(s.lives)
        self.assertEqual(s.score, r.score)


class Th14ReplayTestCase(unittest.TestCase):
    def testNormal(self):
        r = ParseTestReplay("th14_normal")
        self.assertEqual(r.game, "th14")
        self.assertEqual(r.score, 441887950)
        self.assertEqual(r.shot, "SakuyaA")

        s1 = r.stages[0]
        self.assertEqual(s1.stage, 1)
        self.assertEqual(s1.score, 8906850)
        self.assertEqual(game_fields.GetFormatPower("th14", s1.power), "2.79")
        self.assertEqual(s1.piv, 11840)

    def testExtra(self):
        r = ParseTestReplay("th14_extra")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)
        self.assertEqual(r.difficulty, 4)

    def testRoyalflareCorrupted(self):
        r = ParseTestReplay("th14_royalflare")
        self.assertEqual(r.game, "th14")
        r = ParseTestReplay("th14_royalflare2")
        self.assertEqual(r.game, "th14")


class Th143ReplayTestCase(unittest.TestCase):
    def testLevel2(self) -> None:
        r = ParseTestReplay("th143_2_2")
        self.assertEqual(r.name, "WEF         ")
        self.assertEqual(r.score, 2507)
        self.assertEqual(r.shot, "Seija")
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2018, 3, 6, 2, 6, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.scene_game_level, 2)
        self.assertEqual(r.scene_game_scene, 2)
        self.assertEqual(r.slowdown, 0.00)

    def testLevel10(self) -> None:
        r = ParseTestReplay("th143_10_7")
        self.assertEqual(r.name, "WEF         ")
        self.assertEqual(r.score, 138291)
        self.assertEqual(r.shot, "Seija")
        self.assertEqual(
            r.timestamp,
            datetime.datetime(2016, 4, 2, 17, 38, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(r.scene_game_level, 10)
        self.assertEqual(r.scene_game_scene, 7)
        self.assertEqual(r.slowdown, 0.00)


class Th15ReplayTestCase(unittest.TestCase):
    def testHard(self) -> None:
        r = ParseTestReplay("th15_hard")
        self.assertEqual(r.game, "th15")
        self.assertEqual(r.shot, "Reisen")
        self.assertEqual(r.difficulty, 2)
        self.assertEqual(r.score, 3_206_264_130)
        self.assertEqual(r.timestamp.date(), datetime.date(2022, 12, 16))
        self.assertEqual(r.name.rstrip(), "Ruby")
        self.assertEqual(r.slowdown, 0.0)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)

        s1end = r.stages[0]
        self.assertEqual(s1end.stage, 1)
        self.assertEqual(s1end.score, 127_173_790)
        self.assertEqual(game_fields.GetFormatPower("th15", s1end.power), "3.13")
        self.assertEqual(s1end.piv, 56680)
        self.assertEqual(s1end.lives, 5)
        self.assertEqual(s1end.life_pieces, 2)
        self.assertEqual(s1end.bombs, 0)
        self.assertEqual(s1end.bomb_pieces, 0)
        self.assertEqual(s1end.graze, 23629)

    def testExtra(self):
        r = ParseTestReplay("th15_extra")
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.slowdown, 0.028594970703125)
        s = r.stages[0]
        self.assertIsNone(s.piv)
        self.assertIsNone(s.lives)
        self.assertEqual(s.score, r.score)


class Th16ReplayTestCase(unittest.TestCase):
    def testHard(self) -> None:
        r = ParseTestReplay("th16_normal")
        self.assertEqual(r.game, "th16")
        self.assertEqual(r.shot, "CirnoAutumn")
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.score, 4_443_764_340)
        self.assertEqual(r.timestamp.date(), datetime.date(2020, 10, 29))
        self.assertEqual(r.name.rstrip(), "MTR")
        self.assertEqual(r.slowdown, 0.00881195068359375)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)

        s1end = r.stages[0]
        self.assertEqual(s1end.stage, 1)
        self.assertEqual(s1end.score, 18_206_640)
        self.assertEqual(game_fields.GetFormatPower("th16", s1end.power), "3.09")
        self.assertEqual(s1end.piv, 95300)
        self.assertEqual(s1end.lives, 3)
        self.assertEqual(s1end.life_pieces, 0)
        self.assertEqual(s1end.bombs, 3)
        self.assertEqual(s1end.bomb_pieces, 3)
        self.assertEqual(s1end.graze, 4605)
        self.assertEqual(s1end.th16_season_power, 443)

    def testExtra(self):
        r = ParseTestReplay("th16_extra")
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.slowdown, 0.0)
        self.assertEqual(r.shot, "Marisa")
        s = r.stages[0]
        self.assertIsNone(s.piv)
        self.assertIsNone(s.lives)
        self.assertEqual(s.score, r.score)

    def testSpellPractice(self):
        r = ParseTestReplay("th16_spell_practice")
        self.assertEqual(len(r.stages), 0)
        self.assertEqual(r.spell_card_id_format, 9)
        self.assertEqual(r.difficulty, 0)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)


class Th17ReplayTestCase(unittest.TestCase):
    def testLunatic(self) -> None:
        r = ParseTestReplay("th17_lunatic")
        self.assertEqual(r.game, "th17")
        self.assertEqual(r.shot, "MarisaOtter")
        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.score, 9_999_999_990)
        self.assertEqual(r.timestamp.date(), datetime.date(2022, 12, 29))
        self.assertEqual(r.name.rstrip(), "myon")
        self.assertEqual(r.slowdown, 0.02701568603515625)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)

        s1end = r.stages[0]
        self.assertEqual(s1end.stage, 1)
        self.assertEqual(s1end.score, 29_065_620)
        self.assertEqual(game_fields.GetFormatPower("th17", s1end.power), "4.00")
        self.assertEqual(s1end.piv, 47380)
        self.assertEqual(s1end.lives, 3)
        self.assertEqual(s1end.life_pieces, 1)
        self.assertEqual(s1end.bombs, 2)
        self.assertEqual(s1end.bomb_pieces, 2)
        self.assertEqual(s1end.graze, 304)

    def testExtra(self):
        r = ParseTestReplay("th17_extra")
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.slowdown, 0.05368804931640625)
        self.assertEqual(r.shot, "YoumuOtter")
        s = r.stages[0]
        self.assertIsNone(s.piv)
        self.assertIsNone(s.lives)
        self.assertEqual(s.score, r.score)

    def testSpellPractice(self):
        r = ParseTestReplay("th17_spell_practice")
        self.assertEqual(len(r.stages), 0)
        self.assertEqual(r.spell_card_id, 67)
        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)


class Th18ReplayTestCase(unittest.TestCase):
    def testLunatic(self) -> None:
        r = ParseTestReplay("th18_normal")
        self.assertEqual(r.game, "th18")
        self.assertEqual(r.shot, "Sanae")
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.score, 4_552_510_430)
        self.assertEqual(r.timestamp.date(), datetime.date(2022, 5, 4))
        self.assertEqual(r.name.rstrip(), "Aeteas")
        self.assertEqual(r.slowdown, 0.0)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)

        s1end = r.stages[0]
        self.assertEqual(s1end.stage, 1)
        self.assertEqual(s1end.score, 271_832_620)
        self.assertEqual(game_fields.GetFormatPower("th18", s1end.power), "4.00")
        self.assertEqual(s1end.piv, 500_000)
        self.assertEqual(s1end.lives, 2)
        self.assertEqual(s1end.life_pieces, 2)
        self.assertEqual(s1end.bombs, 2)
        self.assertEqual(s1end.bomb_pieces, 2)
        self.assertEqual(s1end.graze, 397)

    def testExtra(self):
        r = ParseTestReplay("th18_extra")
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.slowdown, 1.3594741821289062)
        self.assertEqual(r.shot, "Marisa")
        s = r.stages[0]
        self.assertEqual(s.piv, 500000)
        self.assertEqual(s.score, r.score)

    def testSpellPractice(self):
        r = ParseTestReplay("th18_spell_practice")
        self.assertEqual(len(r.stages), 0)
        self.assertEqual(r.spell_card_id_format, 36)
        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)


class Th20ReplayTestCase(unittest.TestCase):
    def testFullGame(self) -> None:
        r = ParseTestReplay("th20_normal")
        self.assertEqual(r.game, "th20")
        self.assertEqual(r.shot, "ReimuRed")
        self.assertEqual(r.equipment, ("Red", "Common", "Common", "Common"))
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.score, 585_186_620)
        self.assertEqual(r.timestamp.date(), datetime.date(2025, 8, 17))
        self.assertEqual(r.name.rstrip(), "nrook")
        self.assertAlmostEqual(r.slowdown, 0.0818, places=4)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)
        s = r.stages[0]
        self.assertEqual(s.score, 8_030_530)
        self.assertEqual(s.lives, 2)
        self.assertEqual(s.life_pieces, 2)
        self.assertEqual(s.bombs, 4)
        self.assertEqual(s.bomb_pieces, 0)
        self.assertEqual(s.power, 400)
        self.assertEqual(s.piv, 257)

    def testStagePractice(self):
        r = ParseTestReplay("th20_stage_practice")
        self.assertEqual(r.game, "th20")
        self.assertEqual(r.shot, "MarisaYellow2")
        self.assertEqual(r.equipment, ("Yellow2", "Green2", "Yellow", "Green"))
        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.score, 297_003_760)
        self.assertEqual(r.timestamp.date(), datetime.date(2026, 10, 11))
        self.assertEqual(r.name.rstrip(), "NiHoHe")
        self.assertEqual(round(r.slowdown, 1) if r.slowdown is not None else None, 0.3)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.STAGE_PRACTICE)

    def testSpellPractice(self):
        r = ParseTestReplay("th20_spell_practice")
        self.assertEqual(r.game, "th20")
        self.assertEqual(r.shot, "ReimuYellow2")
        self.assertEqual(r.equipment, ("Yellow2", "Red", "Yellow", "Yellow2"))
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.score, 19_480)
        self.assertEqual(r.timestamp.date(), datetime.date(2026, 10, 11))
        self.assertEqual(r.name.rstrip(), "WEF")
        self.assertEqual(round(r.slowdown, 1) if r.slowdown is not None else None, 0.0)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)
        self.assertEqual(r.spell_card_id_format, 113)

    def testBug(self) -> None:
        # Regression test for bug when "Chara" userdata field is set to junk.
        r = ParseTestReplay("th20_kc_bug_report")
        self.assertEqual(r.game, "th20")
        self.assertEqual(r.score, 1520626210)


class AlcoReplayTestCase(unittest.TestCase):
    def testAllClear(self) -> None:
        r = ParseTestReplay("alco_all_clear")
        self.assertEqual(r.game, "alco")
        self.assertEqual(r.score, 8234609)
        self.assertEqual(r.timestamp.date(), datetime.date(2024, 1, 31))
        self.assertEqual(r.name.rstrip(), "WEF")
        self.assertAlmostEqual(r.slowdown, 0.0, places=4)
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)

        s1end = r.stages[0]
        self.assertEqual(s1end.stage, 1)
        self.assertEqual(s1end.score, 1269907)


class Th06CReplayTestCase(unittest.TestCase):
    def testLunatic(self) -> None:
        r = ParseTestReplay("th6c_lunatic")
        self.assertEqual(r.version, "1.03")
        self.assertEqual(r.score, 70547420)

        s1 = r.stages[0]
        self.assertEqual(s1.score, 8745000)
        self.assertEqual(s1.power, 78)
        self.assertEqual(s1.lives, 2)
        self.assertEqual(s1.bombs, 3)
        self.assertEqual(s1.th06_rank, 32)

        s3 = r.stages[2]
        self.assertEqual(s3.score, 61369280)
        self.assertEqual(s3.power, 128)
        self.assertEqual(s3.lives, 4)
        self.assertEqual(s3.bombs, 3)


class Th06NCReplayTestCase(unittest.TestCase):
    def testSpellPractice(self) -> None:
        r = ParseTestReplay("th6nc_spell_practice")
        self.assertEqual(r.game, "th06nc")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)
        self.assertEqual(r.spell_card_id, 54)
        self.assertEqual(r.spell_card_id_format, 55)

    def testNormal(self) -> None:
        r = ParseTestReplay("th6nc_normal")
        self.assertEqual(r.difficulty, 1)
        self.assertEqual(r.score, 76770000)

        s5 = r.stages[4]
        self.assertEqual(s5.score, 55815400)
        self.assertEqual(s5.power, 125)
        self.assertEqual(s5.lives, 2)
        self.assertEqual(s5.bombs, 3)

        s6 = r.stages[5]
        self.assertEqual(s6.score, 76770000)

    def testChallenge(self) -> None:
        r = ParseTestReplay("th6nc_challenge")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.NC_CHALLENGE)
        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.version, "1.07")

        s2 = r.stages[1]
        self.assertEqual(s2.score, 33761470)
        self.assertEqual(s2.misses, -2)

        s4 = r.stages[3]
        self.assertEqual(s4.power, 125)
        self.assertEqual(s4.misses, 9)

    def testChallenge2(self) -> None:
        r = ParseTestReplay("th6nc_challenge_2")

        s5 = r.stages[4]
        self.assertEqual(s5.misses, 258)


class Th06NC108ReplayTestCase(unittest.TestCase):
    def testSpellPractice(self) -> None:
        r = ParseTestReplay("th6nc_108_spell_practice")
        self.assertEqual(r.game, "th06nc")
        self.assertEqual(r.version, "1.08")
        self.assertEqual(r.shot, "ReimuB")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.SPELL_PRACTICE)
        self.assertEqual(r.spell_card_id, 99)
        self.assertEqual(r.spell_card_id_format, 100)
        self.assertEqual(r.score, 2027360)

    def testSpellPracticeV109(self) -> None:
        r = ParseTestReplay("th6nc_109_spell_practice")
        self.assertEqual(r.game, "th06nc")
        self.assertEqual(r.version, "1.09")
        self.assertEqual(r.score, 6053030)

    def testStandard(self) -> None:
        r = ParseTestReplay("th6nc_108_standard")
        self.assertEqual(r.game, "th06nc")
        self.assertEqual(r.version, "1.08")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.FULL_GAME)
        self.assertEqual(r.difficulty, 3)
        self.assertEqual(r.shot, "ReimuB")
        self.assertEqual(r.score, 231476160)
        self.assertEqual(len(r.stages), 6)

        s1 = r.stages[0]
        self.assertEqual(s1.stage, 1)
        self.assertEqual(s1.score, 11347080)
        self.assertEqual(s1.lives, 3)
        self.assertEqual(s1.bombs, 3)
        self.assertEqual(s1.power, 82)

        s6 = r.stages[5]
        self.assertEqual(s6.stage, 6)
        self.assertEqual(s6.score, 231476160)

    def testStandardV109(self) -> None:
        r = ParseTestReplay("th6nc_109_standard")
        self.assertEqual(r.game, "th06nc")
        self.assertEqual(r.version, "1.09")
        self.assertEqual(r.score, 13474700)
        self.assertEqual(len(r.stages), 2)

        s1 = r.stages[0]
        self.assertEqual(s1.stage, 1)
        self.assertEqual(s1.score, 12544120)
        self.assertEqual(s1.lives, 3)
        self.assertEqual(s1.bombs, 3)
        self.assertEqual(s1.power, 85)

        s2 = r.stages[1]
        self.assertEqual(s2.stage, 2)
        self.assertEqual(s2.score, 13474700)

    def testChallenge(self) -> None:
        r = ParseTestReplay("th6nc_108_challenge")
        self.assertEqual(r.game, "th06nc")
        self.assertEqual(r.version, "1.08")
        self.assertEqual(r.replay_type, game_ids.ReplayTypes.NC_CHALLENGE)
        self.assertEqual(r.difficulty, 4)
        self.assertEqual(r.shot, "MarisaB")
        self.assertEqual(r.score, 429891140)
        self.assertEqual(len(r.stages), 1)
        self.assertEqual(r.stages[0].stage, 7)

    def testChallengeV109(self) -> None:
        r = ParseTestReplay("th6nc_109_challenge")
        self.assertEqual(r.game, "th06nc")
        self.assertEqual(r.version, "1.09")
        self.assertEqual(r.score, 240212890)
        self.assertEqual(len(r.stages), 1)
        self.assertEqual(r.stages[0].stage, 7)
