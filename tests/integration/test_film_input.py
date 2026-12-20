"""The actual route driver must never record an attempted click as a host vote."""
import sys,pathlib,unittest
from types import SimpleNamespace as N
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from film_input import VoteReceipts,press_visible
class BallotLog(unittest.TestCase):
 def test_ack_only_own_expected_vote_and_one_receipt(self):
  v=VoteReceipts();v.expect(4,'a','k','one')
  def r(status=200,**changes):
   d=dict(type='choice',rev=4,key='k',option='one',**{});d.update(changes)
   return N(status=status,url='http://127.0.0.1/api/action',request=N(method='POST',post_data_json=d))
  for res,s in [(r(409),'a'),(r(rev=5),'a'),(r(),'b'),(r(option='two'),'a'),(r(type='loaded'),'a')]:v.observe(res,s)
  self.assertEqual(v.drain(),[])
  v.observe(r(),'a');v.observe(r(),'a');self.assertEqual(v.drain(),[((4,'a','k'),'one')]);self.assertEqual(v.drain(),[])
class Pointer(unittest.IsolatedAsyncioTestCase):
 async def test_obscured_disabled_or_denied_never_sent(self):
  from unittest.mock import AsyncMock
  for xy,expected in [([None],0),([[5,8],None],1),([[5,8],[9,10]],2)]:
   page=N(evaluate=AsyncMock(side_effect=xy),mouse=N(click=AsyncMock()))
   self.assertEqual(await press_visible(page,0,['one']),expected==2);self.assertEqual(page.mouse.click.await_count,expected)
