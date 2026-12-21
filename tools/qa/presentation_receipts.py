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

class ReceiptJournal:
    """Small append-only recovery notes; one line per changed frame or second of repeated reports."""
    def __init__(self,path,limit=20000):
        import json
        self.limit=limit;self.written=0;self.path=path;path.parent.mkdir(parents=True,exist_ok=True)
        self.file=path.open('x',encoding='ascii',buffering=1);self.last=None;self.format=json.dumps
    def add(self,rev,pos,observed):
        if any(type(x) is not int or x<0 for x in (rev,pos,observed)):return
        if self.written>=self.limit:return
        if self.last and self.last[:2]==(rev,pos) and observed-self.last[2]<1000:return
        self.file.write(self.format([rev,pos,observed],separators=(',',':'))+'\n');self.last=(rev,pos,observed);self.written+=1
    def close(self):self.file.close()

def recover_journal(path):
    import json
    hits=ReceiptRuns();raw=path.read_bytes().splitlines(keepends=True)
    for i,line in enumerate(raw):
        if not line.endswith(b'\n'):
            if i==len(raw)-1:break
            raise ValueError('incomplete interior receipt')
        values=json.loads(line)
        if not isinstance(values,list) or len(values)!=3 or any(type(x) is not int or x<0 for x in values):raise ValueError('invalid numeric receipt')
        hits.add(*values)
    return hits.export()
