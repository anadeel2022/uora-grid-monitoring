"""Install optional experiment-local ranking callbacks without changing scheduler ABI."""
import sys
from pathlib import Path
f=Path(sys.argv[1])/'src/wifi/model/he/rr-multi-user-scheduler.cc'
s=f.read_text()
def patch(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
patch('MultiUserScheduler::TxFormat\nRrMultiUserScheduler::TrySendingBsrpTf()', '''// One AP per process. Both callbacks default to empty for legacy runs.
std::function<double(Mac48Address)> transferPollScore;
std::function<double(Mac48Address)> transferBasicScore;
MultiUserScheduler::TxFormat
RrMultiUserScheduler::TrySendingBsrpTf()''')
patch('    if (enhanced) {\n        size_t i=0;', '''    if (transferPollScore) {
        size_t i=0;
        std::map<uint16_t,double> score;
        for (const auto& x : m_staListUl) {
            prior[x.aid]=i++;
            score[x.aid]=transferPollScore(x.address);
        }
        m_staListUl.sort([&score](const MasterInfo& a,const MasterInfo& b){
            return score.at(a.aid)>score.at(b.aid);
        });
    }
    if (enhanced) {
        size_t i=0;''')
patch('    if (enhanced) {\n        m_staListUl.sort([&prior]', '''    if (enhanced || transferPollScore) {
        m_staListUl.sort([&prior]''')
patch('    if (revisionBacklogPriority)\n', '''    std::map<uint16_t, size_t> transferPrior;
    if (transferBasicScore) {
        size_t i=0;
        std::map<uint16_t,double> score;
        for(const auto& x : m_staListUl) {
            transferPrior[x.aid]=i++;
            score[x.aid]=transferBasicScore(x.address);
        }
        m_staListUl.sort([&score](const MasterInfo& a,const MasterInfo& b){
            return score.at(a.aid)>score.at(b.aid);
        });
    }
    if (revisionBacklogPriority)
''')
patch('    }, true);\n\n    if (txVector.GetHeMuUserInfoMap().empty())','''    }, true);
    if (transferBasicScore) {
        m_staListUl.sort([&transferPrior](const MasterInfo& a,const MasterInfo& b){
            return transferPrior.at(a.aid)<transferPrior.at(b.aid);
        });
    }
    if (txVector.GetHeMuUserInfoMap().empty())''')
f.write_text(s)
