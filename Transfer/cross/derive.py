"""Run in Transfer/ to generate the diagnostic scenario and the independent six-slot validator."""
from pathlib import Path
p=Path('code/final-uora.cc').read_text()
def change(before,after):
    global p
    assert p.count(before)==1,before
    p=p.replace(before,after)
change('learner=rule=="cucb"','learner=rule=="mixc"||rule=="mixw"||rule=="cucb"')
change('if(rule=="grid"||rule=="age"||rule=="oldest"){','if(rule=="mixw"||rule=="pollw"||rule=="grantw"||rule=="grid"||rule=="age"||rule=="oldest"){')
change('if(rule=="grid"){std::ifstream','if(rule=="mixw"||rule=="pollw"||rule=="grantw"||rule=="grid"){std::ifstream')
change('if(rule!="oldest")transferPollScore=discover;', 'if(rule!="grantw" && rule!="mixw" && rule!="oldest")transferPollScore=discover;')
change('    transferBasicScore=ageOf;', '    if(rule!="pollw")transferBasicScore=ageOf;')
change('(scheduler=="sa"||learner)?0:', '(scheduler=="sa"||(learner&&scheduler!="mixw"&&scheduler!="mixc"))?0:')
Path('cross/final-uora.cc').write_text(p)
v=Path('check_bandits.cc').read_text()
for src,dst in [('analysis/learner_checks','cross/analysis/learner_checks'),('{"cucb","binary","range","cts"}','{"mixc","mixw"}'),('"raw/"','"cross/raw/"'),('ur.size()==9','ur.size()==6'),('slot<9','slot<6'),('ranked[8]','ranked[5]'),('<<9*k','<<6*k'),('rows==192','rows==96')]:
    assert v.count(src)==1,src
    v=v.replace(src,dst)
Path('cross/replay.cc').write_text(v)

