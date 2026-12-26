"""Apply narrowly scoped, auditable experiment hooks to the pinned ns-3 source."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(name,old,new):
 p=root/name;s=p.read_text(); assert s.count(old)==1,(name,old[:60],s.count(old));p.write_text(s.replace(old,new))
edit('src/wifi/model/ap-wifi-mac.h','#include "wifi-mac.h"','#include "wifi-mac.h"\n#include <functional>')
edit('src/wifi/model/ap-wifi-mac.h','    void SetBufferStatus(uint8_t tid, Mac48Address address, uint8_t size);','''    void SetBufferStatus(uint8_t tid, Mac48Address address, uint8_t size);
    // Experiment-only information gate. False suppresses observer update, not reception/ACK.
    std::function<bool(uint8_t, Mac48Address, uint8_t, bool)> revisionReportHook;
''')
edit('src/wifi/model/qos-frame-exchange-manager.cc','''                StaticCast<ApWifiMac>(m_mac)->SetBufferStatus(
                    hdr.GetQosTid(),
                    mpdu->GetOriginal()->GetHeader().GetAddr2(),
                    hdr.GetQosQueueSize());''','''                auto ap = StaticCast<ApWifiMac>(m_mac);
                auto addr = mpdu->GetOriginal()->GetHeader().GetAddr2();
                bool isNull = (hdr.GetType() == WIFI_MAC_QOSDATA_NULL);
                if (!ap->revisionReportHook || ap->revisionReportHook(
                        hdr.GetQosTid(), addr, hdr.GetQosQueueSize(), isNull))
                {
                    ap->SetBufferStatus(hdr.GetQosTid(), addr, hdr.GetQosQueueSize());
                }''')
edit('src/wifi/model/he/rr-multi-user-scheduler.h','#include <list>','#include <list>\n#include <functional>')
edit('src/wifi/model/he/rr-multi-user-scheduler.h','    void SetBtfnRaRus (size_t) override;','''    void SetBtfnRaRus (size_t) override;
    // Experiment hooks; empty callbacks preserve upstream behavior.
    bool revisionBacklogPriority = false;
    std::function<bool()> revisionPollHook;
    std::function<void(bool)> revisionBasicHook;
''')
edit('src/wifi/model/he/rr-multi-user-scheduler.cc','''    m_trigger.SetUlLength(ulLength);

    return UL_MU_TX;
}

MultiUserScheduler::TxFormat
RrMultiUserScheduler::TrySendingBasicTf()''','''    m_trigger.SetUlLength(ulLength);
    if (revisionPollHook && revisionPollHook())
    {
        return TrySendingBasicTf();
    }
    return UL_MU_TX;
}

MultiUserScheduler::TxFormat
RrMultiUserScheduler::TrySendingBasicTf()''')
edit('src/wifi/model/he/rr-multi-user-scheduler.cc','''    // only consider stations that have setup the current link and do not have
    // reported a null queue size''','''    if (revisionBasicHook) { revisionBasicHook(false); }
    if (revisionBacklogPriority)
    {
        // Only AP-received BSR state; stable credit order breaks equal-backlog ties.
        m_staListUl.sort([this](const MasterInfo& a, const MasterInfo& b) {
            auto qa = m_apMac->GetMaxBufferStatus(a.address);
            auto qb = m_apMac->GetMaxBufferStatus(b.address);
            return (qa == 255 ? 0 : qa) > (qb == 255 ? 0 : qb);
        });
    }
    // only consider stations that have setup the current link and do not have
    // reported a null queue size''')
edit('src/wifi/model/he/rr-multi-user-scheduler.cc','''    UpdateCredits(m_staListUl, maxDuration, txVector);

    return UL_MU_TX;''','''    UpdateCredits(m_staListUl, maxDuration, txVector);
    if (revisionBasicHook) { revisionBasicHook(true); }
    return UL_MU_TX;''')
# Upstream MU-EDCA edits cast non-QoS beacon/management TXOPs to QosTxop.
# Guard those casts, and allow ordinary DCF to schedule its future DIFS/backoff.
p=root/'src/wifi/model/channel-access-manager.cc';s=p.read_text();assert s.count('if (StaticCast<QosTxop>(txop)->EdcaDisabled(m_linkId) )')==2
s=s.replace('if (StaticCast<QosTxop>(txop)->EdcaDisabled(m_linkId) )','if (txop->IsQosTxop() && StaticCast<QosTxop>(txop)->EdcaDisabled(m_linkId))')
s=s.replace('!(StaticCast<QosTxop>(txop)->EdcaDisabled(m_linkId))','(!txop->IsQosTxop() || !StaticCast<QosTxop>(txop)->EdcaDisabled(m_linkId))');p.write_text(s)
edit('src/wifi/model/txop.cc','''    if (HasFramesToTransmit(linkId) && GetLink(linkId).access == NOT_REQUESTED && 
        GetLink(linkId).backoffStart <= Simulator::Now())''','''    if (HasFramesToTransmit(linkId) && GetLink(linkId).access == NOT_REQUESTED)''')
