from unittest import TestCase
from unittest.mock import Mock, call

from lucidate.engine.rules.expire import create_expire


class TestExpired(TestCase):
	def test_create(self):
		mock_context = Mock()
		mock_context.dbmgr.execute = Mock()
		mock_context.dbmgr.debug = True
		mock_context.dbmgr.plhd = '?'
		mock_context.dbmgr.fetch = Mock()
		mock_context.dbmgr.mk_tablename.return_value = "mock.tablename"
		mock_context.dbmgr.fetch.side_effect = [[],
		    [[100, "faux_folder", 0,
		    "Delete expired email", "Delete expired email",
		     None, None]],
		    [],
            [[100, "faux_folder", 100, '0','lucidate.engine.conditions.timebased.IsExpired',
              f'If email is older than 3 days',
              '{"max_age": "3 days"}','0|0', None]],
			[],
            [[100, "hash", "engine.actions.delete.DeleteAction",
              f'{{"label": "faux_folder"}}', 'description', None]],
            [],
            [[200, "hash", "engine.actions.logic.NoOp", '{}', 'description', None]],
            [],
		]


		retval = create_expire(mock_context, "faux_folder", "30 days")
		mock_context.dbmgr.execute.assert_has_calls([
			call('INSERT INTO mock.tablename ([folder_fqn],[ordinal],[name],[description],[head_condition]) VALUES (?,?,?,?,?)', ['faux_folder', 0, 'Delete expired email', 'Delete expired email', 0]),
			call('INSERT INTO mock.tablename ([folder_fqn],[rule_id],[lineage],[handler],[description],[behavior],[children]) VALUES (?,?,?,?,?,?,?)', ['faux_folder', 100, '0', 'lucidate.engine.conditions.timebased.IsExpired', 'If email is older than 30 days', '{"max_age": "30 days"}', '0|0']),
		    call('INSERT INTO mock.tablename ([hash],[handler],[behavior],[description]) VALUES (?,?,?,?)', ['d2ed2a38c69052f528176edc1180562be5c0f047', 'engine.actions.delete.DeleteAction', '{"label": "faux_folder"}', 'Remove label faux_folder']),
		    call('INSERT INTO mock.tablename ([hash],[handler],[behavior],[description]) VALUES (?,?,?,?)', ['a8e86833dbff7dcb5226910e069356b083bfc740', 'engine.actions.logic.NoOp', '{}', 'Remove label faux_folder'])
		])
		mock_context.dbmgr.fetch.assert_has_calls([
			call('SELECT "seqid","hash","handler","behavior","description","thaum_update_ts" FROM mock.tablename WHERE [hash] = ?', ['d2ed2a38c69052f528176edc1180562be5c0f047']),
			call('SELECT "seqid","hash","handler","behavior","description","thaum_update_ts" FROM mock.tablename WHERE [hash] = ?', ['d2ed2a38c69052f528176edc1180562be5c0f047']),
			call('SELECT "seqid","hash","handler","behavior","description","thaum_update_ts" FROM mock.tablename WHERE [hash] = ?', ['a8e86833dbff7dcb5226910e069356b083bfc740']),
			call('SELECT "seqid","hash","handler","behavior","description","thaum_update_ts" FROM mock.tablename WHERE [hash] = ?', ['a8e86833dbff7dcb5226910e069356b083bfc740'])
		])


