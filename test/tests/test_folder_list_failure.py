import unittest
from queue import Queue
from unittest.mock import Mock

from offlineimap.accounts import SyncableAccount
from offlineimap.error import OfflineImapError
from offlineimap.ui.Machine import MachineUI
from offlineimap.ui.UIBase import UIBase


class TestFolderListFailure(unittest.TestCase):
    def test_skipped_account_is_reported_at_exit(self):
        for ui_class in (UIBase, MachineUI):
            with self.subTest(ui=ui_class):
                ui = object.__new__(ui_class)
                ui.exc_queue = Queue()
                ui.logger = Mock()
                ui.warn = Mock()
                ui._printData = Mock()
                ui.debuglist = []
                ui.uidval_problem = False
                account = Mock()
                account.ui = ui
                account.utf_8_support = False
                account.getconfint.return_value = 0
                account.remoterepos.getfolders.side_effect = OfflineImapError(
                    'Cannot list folders', OfflineImapError.ERROR.REPO)

                SyncableAccount._SyncableAccount__sync(account)
                account.localrepos.getfolders.assert_not_called()
                with self.assertRaises(SystemExit) as exit_context:
                    ui.terminate()
                self.assertEqual(exit_context.exception.code, 1)
