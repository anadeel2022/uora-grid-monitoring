"""Apply the optional single-debit sensitivity switch to the instrumented fork."""
import sys
from pathlib import Path
p=Path(sys.argv[1])/'src/wifi/model/he/rr-multi-user-scheduler.cc'
s=p.read_text()
key='        candidate.first->credits -= debitsPerMhz * HeRu::GetBandwidth(mapIt->second.ru.GetRuType());'
assert s.count(key)==1
p.write_text(s.replace(key,'        if (!std::getenv("UORA_SINGLE_CHARGE"))\n        {\n    '+key+'\n        }'))
