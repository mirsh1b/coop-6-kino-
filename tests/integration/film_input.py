"""QA only: use a real pointer on a visible exposed control. This code never changes
the DOM, writes to the host, or changes the displayed scene/clock."""
from urllib.parse import urlsplit

HIT = """([index,labels,confirm])=>{
 const sheet=document.getElementById('choice-sheet');
 if(!sheet||sheet.hidden||sheet.hasAttribute('data-transport-hold'))return null;
 const buttons=[...sheet.querySelectorAll('#answers button')];
 if(buttons.length!==labels.length||buttons.some((b,i)=>b.textContent!==labels[i]))return null;
 const option=buttons[index];if(!option)return null;
 if(confirm&&option.getAttribute('aria-pressed')!=='true')return null;
 const e=confirm?sheet.querySelector('#confirm'):option;
 if(!e||e.disabled||!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))return null;
 const r=e.getBoundingClientRect(),x=r.left+r.width*.5,y=r.top+r.height*.5,h=document.elementFromPoint(x,y);
 return r.width>0&&r.height>0&&h&&e.contains(h)?[x,y]:null;
}"""

async def press_visible(page,index,labels):
 if not isinstance(index,int) or index<0 or index>=len(labels):return False
 for confirm in (False,True):
  xy=await page.evaluate(HIT,[index,labels,confirm])
  if xy is None:return False
  await page.mouse.click(*xy) # Chromium/Edge trusted pointer; no locator.force, dispatch, JS click, or HTTP vote.
 return True # only two attempted clicks, NOT an accepted vote

class VoteReceipts:
 """Report only a positive server response to this seat's expected native input."""
 def __init__(self):self.expected={};self.seen=set()
 def expect(self,rev,seat,key,option):self.expected[(rev,seat,key)]=option
 def observe(self,response,seat):
  req=response.request
  if req.method!='POST' or response.status!=200 or urlsplit(response.url).path!='/api/action':return
  data=req.post_data_json
  if not isinstance(data,dict) or data.get('type')!='choice':return
  t=(data.get('rev'),seat,data.get('key'))
  if t in self.expected and self.expected[t]==data.get('option'):self.seen.add(t)
 def drain(self):
  items=[(t,self.expected[t]) for t in self.seen];self.seen.clear();return items
