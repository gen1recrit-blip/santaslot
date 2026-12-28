"""small helper for edits: ed(file in src, (old, new), ...) says when something is not there"""
R='/home/claude/gladiator/game/src/'
def ed(f,*P):
    s=open(R+f).read()
    for a,b in P:
        if a not in s: print('NOT FOUND in',f,':',a[:90])
        s=s.replace(a,b,1)
    open(R+f,'w').write(s)
