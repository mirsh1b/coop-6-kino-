"""Small bounded QA ledger of already sent presentation acknowledgements. Never retain URLs or session data."""
class ReceiptRuns:
    def __init__(self, limit=20000):
        self.limit=limit;self.rows=[];self.dropped=0
    def add(self,rev,pos,observed):
        if any(type(x) is not int or x<0 for x in (rev,pos,observed)):return
        if self.rows and self.rows[-1][:2]==[rev,pos]:
            self.rows[-1][3]=max(observed,self.rows[-1][3]);self.rows[-1][4]+=1;return
        if len(self.rows)>=self.limit:
            self.dropped+=1;return
        self.rows.append([rev,pos,observed,observed,1])
    def export(self):
        return {'schema':1,'evidence':'host-observed existing GET acknowledgements of prior display, not physical presentation timestamps or a continuous screening','fields':['sceneRev','reportedPositionMs','firstObservedEpochMs','lastObservedEpochMs','requests'],'runs':self.rows,'omittedAtLimit':self.dropped}
