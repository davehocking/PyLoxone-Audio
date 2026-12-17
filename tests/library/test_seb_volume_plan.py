"""Primary-owned immutable planning contract, independently applied to the real product."""
import copy
from types import SimpleNamespace
import pytest
from pyloxone_audio.grouping import plan_volume_targets
from pyloxone_audio.native import AudioCommandError

def cases(m, heldout):
    def ordinary_room():
        for wanted in (0,45,100):
            for levels in ({},{1:None},{1:True},{1:10,2:38}):
                original=copy.deepcopy(levels)
                assert m.plan_volume_targets((1,),wanted,levels,room_only=True)=={1:wanted}
                assert levels==original
    def group_math():
        for players,levels,wanted,expected in [((1,2),{1:10,2:38},45,{1:31,2:59}),((2,1),{1:0,2:100},100,{2:100,1:50}),((1,2,3),{1:0,2:1,3:1},0,{1:0,2:0,3:0}),((1,2),{1:10,2:11},11,{1:10,2:11})]:
            original=copy.deepcopy(levels)
            assert m.plan_volume_targets(players,wanted,levels)==expected
            assert levels==original
    def invalid_percent():
        for percent in (True,False,-1,101,2.5,'50',None):
            try:m.plan_volume_targets((1,),percent,{},room_only=True)
            except ValueError:continue
            assert False, ('invalid percent',type(percent).__name__)
    def group_missing():
        for bad in (None,True,False,1.5,-1,101,'20'):
            try:m.plan_volume_targets((1,2),45,{1:10,2:bad})
            except m.AudioCommandError:continue
            assert False, ('invalid group level',type(bad).__name__)
    def invalid_players():
        for players in ((),(1,1),(True,),(-1,),(0,),(2**31,),('1',),[1],None):
            try:m.plan_volume_targets(players,45,{},room_only=True)
            except ValueError:continue
            assert False, 'invalid players'
    def invalid_room_scope():
        for players,room in [((1,2),True),((1,),1),((1,),None),((1,),'true')]:
            try:m.plan_volume_targets(players,45,{1:10,2:20},room_only=room)
            except ValueError:continue
            assert False,'invalid room scope'
    def held_room_no_read():
        class Unreadable:
            def get(self,*args):raise AssertionError('absolute room must not inspect levels')
        assert m.plan_volume_targets((2**31-1,),37,Unreadable(),room_only=True)=={2**31-1:37}
    def held_matrix():
        for a in range(0,101,10):
            for b in range(0,101,10):
                for wanted in (0,1,30,99,100):
                    levels={17:a,3:b,99:44};old=copy.deepcopy(levels)
                    mean=(a+b+1)//2
                    expected={17:max(0,min(100,a+wanted-mean)),3:max(0,min(100,b+wanted-mean))}
                    assert m.plan_volume_targets((17,3),wanted,levels)==expected
                    assert levels==old
    def held_enum_subclasses():
        class Number(int):pass
        for p,w,r in [((Number(1),),30,True),((1,),Number(30),True),((1,),30,Number(1))]:
            try:m.plan_volume_targets(p,w,{},room_only=r)
            except ValueError:continue
            assert False,'strict scalar types'
    def held_large():
        players=tuple(range(1,257));levels={p:50 for p in players}
        assert m.plan_volume_targets(players,0,levels)==dict.fromkeys(players,0)
        try:m.plan_volume_targets(tuple(range(1,258)),1,levels)
        except ValueError:pass
        else:assert False,'bounded participants'
    public=[ordinary_room,group_math,invalid_percent,group_missing,invalid_players,invalid_room_scope]
    private=[held_room_no_read,held_matrix,held_enum_subclasses,held_large]
    return private if heldout=='heldout' else public+private if heldout=='all' else public

m=SimpleNamespace(plan_volume_targets=plan_volume_targets,AudioCommandError=AudioCommandError)
@pytest.mark.parametrize("case",cases(m,"all"),ids=lambda case:case.__name__)
def test_product_volume_plan(case):
    case()
