# test_read_games.py
# Copyright 2024 Roger Marsh
# Licence: See LICENCE (BSD licence)

"""Test processing of tokens found by games module at end of buffer.

Added because three errors for PGN Result tag, 'Result "', were seen in
the purchased version of TWIC downloads for weeks 1 through 1500 when
importing into a ChessTab database.  Changing the buffer size from the
default 10,000,000 to 10,000,001 caused the errors to disappear, so there
is nothing wrong with the file being imported.

"""

import unittest
import io

from .. import parser
from .. import game_strict_pgn


class _BasePGN(unittest.TestCase):
    """Provide PGN parser using GameStrictPGN and get() to read PGN text.

    Subclasses override setUp() to use alternatives to GameStrictPGN.

    """

    def setUp(self):
        self.pgn = parser.PGN(game_class=game_strict_pgn.GameStrictPGN)

    def tearDown(self):
        del self.pgn

    def get(self, text, size):
        """Return Game instances derived from text using buffer size bytes."""
        return [g for g in self.pgn.read_games(io.StringIO(text), size)]

    def shared_test(self, games):
        """The tests for all cases."""
        ae = self.assertEqual
        ae(len(games), 2)
        for game in games:
            ae(game.state, None)
        for game, text in zip(games, (self.game1, self.game2)):
            ae("".join(game.pgn_text), self.compare_text(text))


class _NoWhitespacePGN(_BasePGN):
    """Setup input text with no whitespace."""

    def setUp(self):
        super().setUp()
        self.game1 = '[Event"Test1"][Result"*"]e4*'
        self.game2 = '[Event"Test2"][Result"1-0"]d41-0'
        self.len_game1 = len(self.game1)
        self.len_game2 = len(self.game2)
        self.text = "".join((self.game1, self.game2))

    def compare_text(self, text):
        """Return text as original had nothing which parser removes."""
        return text


class _WhitespacePGN(_BasePGN):
    """Setup input text with whitespace similar to PGN file structure."""

    def setUp(self):
        super().setUp()
        self.game1 = '[Event "Test1"]\n[Result "*"]\n1. e4 *\n'
        self.game2 = '[Event "Test2"]\n[Result "1-0"]\n1. d4 1-0\n'
        self.len_game1 = len(self.game1)
        self.len_game2 = len(self.game2)
        self.text = "".join((self.game1, self.game2))

    def compare_text(self, text):
        """Return text with all stuff ignored by parser removed."""
        return text.replace(" ", "").replace("\n", "").replace("1.", "")


class _NoWhitespaceCommentPGN(_BasePGN):
    """Setup input text with no whitespace."""

    def setUp(self):
        super().setUp()
        self.game1 = '[Event"Test1"][Result"*"]e4{over\nnewline}*'
        self.game2 = '[Event"Test2"][Result"1-0"]d41-0'
        self.len_game1 = len(self.game1)
        self.len_game2 = len(self.game2)
        self.text = "".join((self.game1, self.game2))

    def compare_text(self, text):
        """Return text as original had nothing which parser removes."""
        return text


class _WhitespaceCommentPGN(_BasePGN):
    """Setup input text with whitespace similar to PGN file structure."""

    def setUp(self):
        super().setUp()
        self.game1 = '[Event "Test1"]\n[Result "*"]\n1. e4 {over\nnewline} *\n'
        self.game2 = '[Event "Test2"]\n[Result "1-0"]\n1. d4 1-0\n'
        self.len_game1 = len(self.game1)
        self.len_game2 = len(self.game2)
        self.text = "".join((self.game1, self.game2))

    def compare_text(self, text):
        """Return text with all stuff ignored by parser removed."""
        text = text.replace(" ", "").replace("\n", "").replace("1.", "")
        return text.replace("overnewline", "over\nnewline")


class _NoWhitespaceReservedPGN(_BasePGN):
    """Setup input text with no whitespace."""

    def setUp(self):
        super().setUp()
        self.game1 = '[Event"Test1"][Result"*"]e4<over\nnewline>*'
        self.game2 = '[Event"Test2"][Result"1-0"]d41-0'
        self.len_game1 = len(self.game1)
        self.len_game2 = len(self.game2)
        self.text = "".join((self.game1, self.game2))

    def compare_text(self, text):
        """Return text as original had nothing which parser removes."""
        return text


class _WhitespaceReservedPGN(_BasePGN):
    """Setup input text with whitespace similar to PGN file structure."""

    def setUp(self):
        super().setUp()
        self.game1 = '[Event "Test1"]\n[Result "*"]\n1. e4 <over\nnewline> *\n'
        self.game2 = '[Event "Test2"]\n[Result "1-0"]\n1. d4 1-0\n'
        self.len_game1 = len(self.game1)
        self.len_game2 = len(self.game2)
        self.text = "".join((self.game1, self.game2))

    def compare_text(self, text):
        """Return text with all stuff ignored by parser removed."""
        text = text.replace(" ", "").replace("\n", "").replace("1.", "")
        return text.replace("overnewline", "over\nnewline")


class _PGNtests:
    """Provide tests for end of buffer at various points in Results tag.

    Three errors were reported for 'Result "' tokens when importing games
    from the purchased version of TWIC downloads for weeks 1 through 1500
    into a ChessTab database after concatenating the unzipped files in
    week order (1, 2, ..., 1500).

    The errors occur for imports from the separate files too.

    These tests try having the end of buffer occur at various points in
    the Result tag.  One of which gives a token 'Result "'.

    The error is not seen in the tests.

    """

    def test_001_all_buffer_lengths(self):
        for length in range(1, self.len_game1 + self.len_game2 + 2):
            games = self.get(self.text, length)
            self.shared_test(games)


class NoWhitespacePGN(_NoWhitespacePGN, _PGNtests):
    """Do tests with no whitespace."""


class WhitespacePGN(_WhitespacePGN, _PGNtests):
    """Do tests with whitespace."""


class NoWhitespaceCommentPGN(_NoWhitespaceCommentPGN, _PGNtests):
    """Do tests with no whitespace."""


class WhitespaceCommentPGN(_WhitespaceCommentPGN, _PGNtests):
    """Do tests with whitespace."""


class NoWhitespaceReservedPGN(_NoWhitespaceCommentPGN, _PGNtests):
    """Do tests with no whitespace."""


class WhitespaceReservedPGN(_WhitespaceCommentPGN, _PGNtests):
    """Do tests with whitespace."""


class EmbeddedPGN(unittest.TestCase):
    """Find tagged games in other text, including web page source."""

    def test_001_between_games(self):
        first = '<p>&nbsp;[Event "A"] 1. e4 *'
        second = '\n% width: 50%; [Event "B"] 1. d4 1-0'
        text = first + second + "</p>\n"
        pgn = parser.PGN()
        for size in range(1, len(text) + 2):
            with self.subTest(size=size):
                games = list(
                    pgn.read_games(io.StringIO(text), size, embedded=True)
                )
                self.assertEqual(len(games), 2)
                self.assertIsNone(games[0].state)
                self.assertIsNone(games[1].state)
                self.assertEqual(games[0].pgn_text, ['[Event"A"]', "e4", "*"])
                self.assertEqual(
                    games[1].pgn_text, ['[Event"B"]', "d4", "1-0"]
                )
                self.assertEqual(games[0].game_offset, len(first))
                self.assertEqual(games[1].game_offset, len(first + second))

    def test_002_inside_game(self):
        score = (
            '[Event "A;%"] e4 ; [Event "comment"] 1-0\n'
            '% [Event "escape"] 0-1\n'
            "e5 *"
        )
        pgn = parser.PGN()
        (expected,) = pgn.read_games(score)
        text = "<div>; " + score
        for source in (text, io.StringIO(text)):
            (game,) = pgn.read_games(source, size=1, embedded=True)
            self.assertIsNone(game.state)
            self.assertEqual(game.pgn_text, expected.pgn_text)
            self.assertEqual(game.game_offset, len(text))

    def test_003_opt_in(self):
        pgn = parser.PGN()
        text = '% [Event "Example"] e4 *\n'
        self.assertEqual(list(pgn.read_games(text)), [])
        (game,) = pgn.read_games(text, embedded=True)
        self.assertEqual(game.pgn_text, ['[Event"Example"]', "e4", "*"])
        self.assertEqual(list(pgn.read_games("e4 *", embedded=True)), [])
        (game,) = pgn.read_games("e4 *")
        self.assertEqual(game.pgn_text, ["e4", "*"])

    def test_004_unfinished_last_game(self):
        text = '<p>;[Event "A"] e4 * ;[Event "B"] d4'
        for source in (text, io.StringIO(text)):
            first, last = parser.PGN().read_games(
                source, size=3, embedded=True
            )
            self.assertIsNone(first.state)
            self.assertIsNotNone(last.state)
            self.assertEqual(last.game_offset, len(text))

    def test_005_split_tag(self):
        text = ("<p>[text];</p>" * 10) + '[\nEvent\n"A[B]"\n] e4 *'
        (game,) = parser.PGN().read_games(io.StringIO(text), 1, embedded=True)
        self.assertEqual(game.pgn_text, ['[Event"A[B]"]', "e4", "*"])
        self.assertEqual(game.game_offset, len(text))


if __name__ == "__main__":
    runner = unittest.TextTestRunner
    loader = unittest.defaultTestLoader.loadTestsFromTestCase
    runner().run(loader(NoWhitespacePGN))
    runner().run(loader(WhitespacePGN))
    runner().run(loader(NoWhitespaceCommentPGN))
    runner().run(loader(WhitespaceCommentPGN))
    runner().run(loader(NoWhitespaceReservedPGN))
    runner().run(loader(WhitespaceReservedPGN))
    runner().run(loader(EmbeddedPGN))
