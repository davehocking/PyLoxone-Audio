"""Primary-owned immutable tests for the pure pause-state qualification body."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import importlib.util, json, sys

now=datetime(2026,12,3,18,0,tzinfo=timezone.utc)
def sample(**changes):
    row=dict(player_id=7,native_mode='pause',native_power='on',event_idle=True,event_active=False,received_at=now)
    row.update(changes)
    return SimpleNamespace(**row)

def cases(mode):
    rows=[('paused',sample(),7,now,True),('stopped',sample(native_mode='stop'),7,now,True),
          ('off',sample(native_mode='stop',native_power='off'),7,now,True),
          ('legacy-power-absent',sample(native_power=None),7,now,True),
          ('playing',sample(native_mode='play'),7,now,False),('unknown-mode',sample(native_mode=None),7,now,False),
          ('missing',None,7,now,False),('wrong-player',sample(player_id=8),7,now,False),
          ('active-event',sample(event_active=True),7,now,False),('event-unknown',sample(event_active=None),7,now,False),
          ('event-idle-unknown',sample(event_idle=None),7,now,False),('offline',sample(native_power='offline'),7,now,False),
          ('stale',sample(received_at=now-timedelta(seconds=31)),7,now,False),
          ('future',sample(received_at=now+timedelta(seconds=1)),7,now,False),
          ('no-time',sample(received_at=None),7,now,False),('naive',sample(received_at=now.replace(tzinfo=None)),7,now,False)]
    if mode in ('heldout','all'):
        rows += [('age-exact-bound',sample(received_at=now-timedelta(seconds=30)),7,now,True),
                 ('age-over-bound',sample(received_at=now-timedelta(seconds=30,microseconds=1)),7,now,False),
                 ('now-naive',sample(),7,now.replace(tzinfo=None),False),('now-missing',sample(),7,None,False)]
        for field,values in [('event_active',[0,1,'false']),('event_idle',[0,1,'true']),('native_power',['','unknown',1,True]),('native_mode',['idle','Pause',0,False]),('received_at',[1,True,'2026-12-03'])]:
            for index,value in enumerate(values):rows.append((field+'-'+str(index),sample(**{field:value}),7,now,False))
        for index,value in enumerate([True,False,0,-1,2**31,7.0,'7',None]):
            rows.append(('invalid-target-'+str(index),sample(),value,now,False))
            rows.append(('invalid-row-player-'+str(index),sample(player_id=value),7,now,False))
    return rows

import unittest
import zipfile
from pathlib import Path

class PublishedPauseQualification(unittest.TestCase):
    def test_exact_preview_helper_qualifies_only_fresh_quiet_players(self):
        preview_root=Path(__file__).resolve().parents[2]/'preview-build'
        previews=list(preview_root.glob('*-preview.zip'))
        self.assertEqual(len(previews),1)
        from io import BytesIO
        with zipfile.ZipFile(previews[0]) as archive:
            wheels=[n for n in archive.namelist() if '/_wheels/pyloxone_audio-' in n and n.endswith('.whl')]
            self.assertEqual(len(wheels),1)
            with zipfile.ZipFile(BytesIO(archive.read(wheels[0]))) as wheel:
                payload=wheel.read('pyloxone_audio/pause.py')
        namespace={}
        exec(compile(payload,'shipped_audio_pause.py','exec'),namespace)
        for name,row,player,clock,expected in cases('all'):
            with self.subTest(name=name):
                before=None if row is None else vars(row).copy()
                result=namespace['pause_already_satisfied'](row,player,clock)
                self.assertIs(type(result),bool)
                self.assertIs(result,expected)
                if row is not None:self.assertEqual(vars(row),before)

if __name__=='__main__':unittest.main()
