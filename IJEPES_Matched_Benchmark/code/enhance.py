import sys
from pathlib import Path
p=Path(sys.argv[1])/'src/wifi/model/he/rr-multi-user-scheduler.cc'
s=p.read_text()
key='    m_nRaRusBtf = 0;\n\n    // only consider stations'
assert s.count(key)==1
s=s.replace(key,'''    m_nRaRusBtf = 0;
    // A single AC. Use the current credit order for ties, restore it before Basic.
    std::map<uint16_t, size_t> prior;
    const bool enhanced = std::getenv("UORA_DISCOVERY") != nullptr;
    if (enhanced) {
        size_t i=0;
        for (const auto& x : m_staListUl) prior[x.aid]=i++;
        m_staListUl.sort([this](const MasterInfo& a, const MasterInfo& b) {
            auto qa=m_apMac->GetMaxBufferStatus(a.address);
            auto qb=m_apMac->GetMaxBufferStatus(b.address);
            return (qa==255 ? 0 : qa) < (qb==255 ? 0 : qb);
        });
    }

    // only consider stations''')
key='    }, false);\n\n    if (txVector.GetHeMuUserInfoMap().empty())'
assert s.count(key)==1
s=s.replace(key,'''    }, false);
    if (enhanced) {
        m_staListUl.sort([&prior](const MasterInfo& a,const MasterInfo& b) {
            return prior.at(a.aid)<prior.at(b.aid);
        });
    }

    if (txVector.GetHeMuUserInfoMap().empty())''')
p.write_text('#include <cstdlib>\n'+s)
