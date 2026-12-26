/* Experiment instrument based on WiFi_UORA_ns3; GPL-2.0. */
#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/internet-module.h"
#include "ns3/mobility-module.h"
#include "ns3/wifi-module.h"
#include "ns3/spectrum-module.h"
#include "ns3/applications-module.h"
#include "ns3/arp-cache.h"
#include <fstream>
#include <iomanip>
#include <map>
#include <set>
#include <sstream>
#include <tuple>
using namespace ns3;
uint32_t expectedStations=60, payload=1000; double radius=2.0, txDbm=20; bool partialCoverage=false;
bool mixedBytes=false, rings=false, singleCharge=false, originalStop=false;
uint32_t scenarioIndex=0;
uint32_t Bytes(uint32_t sta) {
 if(!mixedBytes || Simulator::Now()<MilliSeconds(1100)) return payload;
 return ((sta/4 + scenarioIndex/4)%2==0) ? 100 : 400;
}
uint32_t Ring(uint32_t sta) {return (sta + scenarioIndex)%4;}
struct Rec { uint32_t sta; double gen, rx=-1; bool initial=false; int send=-999; };
std::map<uint32_t,Rec> packets;
std::ofstream events, phylog;
Ptr<ApWifiMac> ap;
std::string arm, timing;
bool chosen=false, inSelected=false, preInfo=true, positive=false;
double selectedTime=-1;
uint64_t fingerprint=1469598103934665603ULL;
std::vector<std::tuple<uint8_t,Mac48Address,uint8_t>> pending;
uint32_t reports=0, masked=0, selectedReports=0, decisions=0, associated=0, baReady=0;
void RevisionHash(const std::string& s) { for (unsigned char c:s) {fingerprint^=c;fingerprint*=1099511628211ULL;} }
#include <random>
#include <limits>
namespace ns3 {
extern std::function<double(Mac48Address)> transferPollScore;
extern std::function<double(Mac48Address)> transferBasicScore;
}
std::string rule;
bool learner=false,skipRewards=false;
uint32_t rounds=0,per=0; double lastTime=1.920001;
std::map<Mac48Address,uint32_t> idx;
std::map<uint32_t,uint32_t> srcIp;
std::vector<double> factor,latest,rsum,draws;
std::vector<uint32_t> pulls;
std::map<uint32_t,unsigned> current;
std::mt19937 rng;
std::ofstream aud;
double ageOf(Mac48Address a) {
    uint32_t i=idx.at(a);
    auto age=std::max(0.,(Simulator::Now().GetSeconds()-latest.at(i))*1000.);
    return age*factor.at(i);
}
double discover(Mac48Address a) {
    unsigned q=ap->GetMaxBufferStatus(a);
    return ((q==0||q==255)?10000.:0.)+ageOf(a);
}
double bandit(Mac48Address a) {
    auto i=idx.at(a); double k=pulls.at(i);
    if(rule=="cts") return draws.at(i);
    if(!k) return std::numeric_limits<double>::infinity();
    double c=rule=="binary"?.5:2.5;
    return rsum.at(i)/k+c*std::sqrt(2*std::log(double(rounds+1))/k);
}
void drawPosterior(){
    if(rule!="cts")return;
    for(uint32_t i=0;i<expectedStations;i++) {
      double x=std::gamma_distribution<double>(1.+rsum[i])(rng);
      double y=std::gamma_distribution<double>(1.+pulls[i]-rsum[i])(rng);
      draws[i]=x/(x+y);
    }
}
void feedback(){
    if(!learner||current.empty())return;
    if(!skipRewards){
        for(const auto& item:current){
            uint32_t i=item.first;unsigned q=item.second;
            double scale=rule=="range"?64768.:1100.;
            double r=rule=="binary" ? double(q>0) :
                       (q==254?1.:std::min(1.,256.*q/scale))/(1.+double(pulls.at(i))/expectedStations);
            aud<<Simulator::Now().GetNanoSeconds()<<","<<rounds+1<<","<<i<<","<<q<<","<<pulls.at(i)<<","<<r<<","<<bandit(std::find_if(idx.begin(),idx.end(),[i](const auto& x){return x.second==i;})->first)<<"\n";
            pulls.at(i)++;rsum.at(i)+=r;
        }
        rounds++;
        drawPosterior();
    }
    current.clear();skipRewards=false;
}
void Send(Ptr<Socket> socket,uint32_t id) {
 SeqTsHeader h;h.SetSeq(id);auto p=Create<Packet>(Bytes(packets.at(id).sta)-h.GetSerializedSize());p->AddHeader(h);
 packets.at(id).send=socket->Send(p);
}
void Receive(Ptr<Socket> socket) {
 Address from;Ptr<Packet> p;
 while((p=socket->RecvFrom(from))) {SeqTsHeader h;p->RemoveHeader(h);auto it=packets.find(h.GetSeq());if(it!=packets.end()&&it->second.rx<0){
   it->second.rx=Simulator::Now().GetSeconds();
   if(!latest.empty()){
     auto i=srcIp.at(InetSocketAddress::ConvertFrom(from).GetIpv4().Get());
     NS_ABORT_MSG_IF(it->second.sta!=i,"IP mapping");
     latest.at(i)=std::max(latest.at(i),h.GetTs().GetSeconds());
   }
 }}
}
void Initial() {
 associated=ap->GetStaList(0).size();
 for(const auto& kv:ap->GetStaList(0))if(ap->GetBaAgreementEstablishedAsRecipient(kv.second,6))baReady++;
 NS_ABORT_MSG_IF(associated!=expectedStations || baReady!=expectedStations,"Initialization incomplete: "<<associated<<" associated, "<<baReady<<" BlockAck-ready");
 if(positive)for(const auto& kv:ap->GetStaList(0))ap->SetBufferStatus(6,kv.second,0);
 for(auto& kv:packets) {auto& r=kv.second;r.initial=r.gen<1.2 && r.gen+0.08>1.2 && (r.rx<0||r.rx>1.2);}
}
bool Report(uint8_t tid,Mac48Address addr,uint8_t size,bool isNull) {
 bool selected=isNull&&inSelected;
 if(learner && isNull && current.count(idx.at(addr)) && size!=255)
      current.at(idx.at(addr))=std::max(current.at(idx.at(addr)),unsigned(size));
 bool apply=true;
 if(selected) {if(arm=="P")ap->SetBufferStatus(tid,addr,size);selectedReports++;if(arm=="W"||arm=="P") {apply=false;masked++;}}
 if(isNull&&timing=="deferred"&&apply) {pending.emplace_back(tid,addr,size);apply=false;}
 if(Simulator::Now()>=Seconds(1.19)&&Simulator::Now()<Seconds(1.24))
 events<<"report,"<<Simulator::Now().GetNanoSeconds()<<","<<addr<<","<<unsigned(tid)<<","<<unsigned(size)<<","<<isNull<<","<<selected<<","<<apply<<","<<unsigned(ap->GetBufferStatus(tid,addr))<<"\n";
 reports++;return apply;
}
bool Poll() {
 if(!chosen&&Simulator::Now()>=Seconds(1.2)) {
  chosen=true;inSelected=true;selectedTime=Simulator::Now().GetSeconds();
  events<<"selected,"<<Simulator::Now().GetNanoSeconds()<<",0,0,0,0,0,0,0\n";
  return arm=="N";
 }
 return false;
}
void Basic(bool after) {
 if(!after) {
  feedback();
  if(chosen&&inSelected) {inSelected=false;preInfo=false;events<<"preinfo_hash,"<<fingerprint<<",0,0,0,0,0,0,0\n";}
 } else {
  decisions++;
  for(auto x:pending)ap->SetBufferStatus(std::get<0>(x),std::get<1>(x),std::get<2>(x));
  pending.clear();
 }
}
void Tx(uint32_t node,WifiConstPsduMap psdus,WifiTxVector vector,double power) {
 auto now=Simulator::Now();
 std::ostringstream sig;if(preInfo)sig<<now.GetNanoSeconds()<<":"<<node<<":"<<vector<<":";
 bool reportTx=false,basicTx=false;uint32_t bytes=0;std::string users;
 for(const auto& kv:psdus) {
  bytes+=kv.second->GetSize();if(preInfo)sig<<kv.first<<":"<<kv.second->GetSize()<<":";
  for(const auto& mpdu:*kv.second) {
   const auto& hdr=mpdu->GetHeader();if(preInfo)sig<<hdr<<":";
   if(hdr.GetType()==WIFI_MAC_QOSDATA_NULL)reportTx=true;
   if(hdr.IsTrigger()) {CtrlTriggerHeader tf;mpdu->GetPacket()->PeekHeader(tf);if(tf.IsBsrp()){
    reportTx=true;
    if(!rule.empty()){
      NS_ABORT_MSG_IF(!current.empty(),"Previous learner round pending");
      std::ostringstream names;
      for(const auto& u:tf){
        auto id=u.GetAid12();
        if(ap->GetStaList(0).count(id)){
          auto st=idx.at(ap->GetStaList(0).at(id));names<<st<<";";
          if(learner)current[st]=0;
        }
      }
      users=names.str();
      if(learner)skipRewards=inSelected&&arm=="W";
    }
 }if(tf.IsBasic()) {basicTx=true;std::ostringstream u;for(const auto& ui:tf){
   auto a=ui.GetAid12();
   if(rule.empty())u<<a<<";";
   else u<<idx.at(ap->GetStaList(0).at(a))<<";";
 }users=u.str();}}
  }
 }
 if(preInfo)RevisionHash(sig.str());
 if(now>=Seconds(1.19)&&now<Seconds(1.24))events<<"tx,"<<now.GetNanoSeconds()<<","<<node<<","<<bytes<<","<<reportTx<<","<<basicTx<<","<<users<<",0,0\n";
 // Per-transmitter airtime, not a sum interpreted as occupied channel time.
 auto dur=WifiPhy::CalculateTxDuration(psdus,vector,WIFI_PHY_BAND_5GHZ);
 phylog<<now.GetNanoSeconds()<<","<<node<<","<<dur.GetNanoSeconds()<<","<<bytes<<","<<reportTx<<","<<basicTx<<","<<users<<"\n";
}
int main(int argc,char* argv[]) {
 uint32_t seed=1200001,n=60;std::string trace="",out="",scheduler="rr";arm="A";timing="immediate";
 std::string sens="";
 CommandLine cmd;cmd.AddValue("transfer","Trace monitoring comparison with station IDs in PHY log",per);
 cmd.AddValue("stop","Simulation end in s",lastTime);
 cmd.AddValue("weights","Precomputed sensitivity multipliers in station order",sens);
 cmd.AddValue("positive","synthetic zero-prior eligibility control",positive);cmd.AddValue("seed","replication run",seed);cmd.AddValue("trace","fixed offered trace CSV",trace);cmd.AddValue("out","output prefix",out);cmd.AddValue("arm","A W N or placebo P",arm);cmd.AddValue("timing","immediate or deferred",timing);cmd.AddValue("scheduler","rr or backlog",scheduler);cmd.AddValue("stations","station count",n);cmd.AddValue("payload","UDP bytes",payload);cmd.AddValue("radius","metres",radius);cmd.AddValue("power","TX power from 1100 ms",txDbm);cmd.AddValue("partialCoverage","one quarter of uplinks attenuated",partialCoverage);cmd.AddValue("mixedBytes","100/400 byte measurement publishers",mixedBytes);
 cmd.AddValue("rings","Static 4-ring radio profile",rings);
 cmd.AddValue("singleCharge","Charge Basic service only once",singleCharge);
 cmd.AddValue("originalStop","Stop at 1.600001 s",originalStop);
 cmd.AddValue("scenarioIndex","Profile rotation index",scenarioIndex);
 cmd.Parse(argc,argv);
 if(singleCharge) setenv("UORA_SINGLE_CHARGE","1",1); else unsetenv("UORA_SINGLE_CHARGE");
 expectedStations=n;
 if(per){
   rule=scheduler;
   learner=rule=="mixc"||rule=="mixw"||rule=="cucb"||rule=="binary"||rule=="cts"||rule=="range";
   if(learner){
    rng.seed(seed+11317);pulls.assign(n,0);rsum.assign(n,0.);draws.assign(n,0.);drawPosterior();
    aud.open(out+"_learning.csv");aud<<std::setprecision(16)<<"time_ns,round,sta,code,prior,reward,score\n";
    transferPollScore=bandit;
   }
   if(rule=="mixw"||rule=="pollw"||rule=="grantw"||rule=="grid"||rule=="age"||rule=="oldest"){
    factor.assign(n,1.);latest.assign(n,1.1);
    if(rule=="mixw"||rule=="pollw"||rule=="grantw"||rule=="grid"){std::ifstream w(sens);for(auto& f:factor){w>>f;NS_ABORT_MSG_IF(!w||f<1.||f>2.,"weight invalid");}}
    if(rule!="grantw" && rule!="mixw" && rule!="oldest")transferPollScore=discover;
    if(rule!="pollw")transferBasicScore=ageOf;
   }
 }
  if (scheduler=="discovery") setenv("UORA_DISCOVERY","1",1); else unsetenv("UORA_DISCOVERY");
 RngSeedManager::SetSeed(137);RngSeedManager::SetRun(seed);
 Config::SetDefault("ns3::WifiMacQueue::MaxDelay",TimeValue(MilliSeconds(80)));
 Config::SetDefault("ns3::WifiMacQueue::MaxSize",QueueSizeValue(QueueSize("500p")));
 Config::SetDefault("ns3::HeConfiguration::OCwMin",UintegerValue(7));Config::SetDefault("ns3::HeConfiguration::OCwMax",UintegerValue(31));
 Config::SetDefault("ns3::QosTxop::UseExplicitBarAfterMissedBlockAck",BooleanValue(false));Config::SetDefault("ns3::WifiDefaultAckManager::UseExplicitBar",BooleanValue(false));
 Config::SetDefault("ns3::WifiDefaultProtectionManager::EnableMuRts",BooleanValue(false));
 Config::SetDefault("ns3::HtFrameExchangeManager::DisableEDCA",BooleanValue(false));
 Config::SetDefault("ns3::HeFrameExchangeManager::MuTxStartTime",TimeValue(Seconds(1.10)));
 Config::SetDefault("ns3::QosFrameExchangeManager::SetQueueSize",BooleanValue(true));
 for(auto ac: {"Bk","Be","Vi","Vo"}) {
  Config::SetDefault(std::string("ns3::HeConfiguration::Mu")+ac+"Aifsn",UintegerValue(0));
  Config::SetDefault(std::string("ns3::HeConfiguration::Mu")+ac+"CwMin",UintegerValue(32767));
  Config::SetDefault(std::string("ns3::HeConfiguration::Mu")+ac+"CwMax",UintegerValue(32767));
  Config::SetDefault(std::string("ns3::HeConfiguration::")+ac+"MuEdcaTimer",TimeValue(MicroSeconds(1998848)));
 }
 Config::SetDefault("ns3::WifiRemoteStationManager::MaxSsrc",UintegerValue(32));Config::SetDefault("ns3::WifiRemoteStationManager::MaxSlrc",UintegerValue(32));
 Config::SetDefault("ns3::WifiMac::VO_MaxAmpduSize",UintegerValue(65535));Config::SetDefault("ns3::WifiMac::VO_MaxAmsduSize",UintegerValue(0));
 NodeContainer stas,aps;stas.Create(n);aps.Create(1);
 MobilityHelper mobility;mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");mobility.Install(stas);mobility.Install(aps);
 for(uint32_t i=0;i<n;i++){
   const double distance=rings? 5.0*(1+Ring(i)):radius;
   stas.Get(i)->GetObject<MobilityModel>()->SetPosition(Vector(distance*cos(6.283185*i/n),distance*sin(6.283185*i/n),0));
 }
 auto channel=CreateObject<MultiModelSpectrumChannel>();channel->AddPropagationLossModel(CreateObject<LogDistancePropagationLossModel>());channel->SetPropagationDelayModel(CreateObject<ConstantSpeedPropagationDelayModel>());
 SpectrumWifiPhyHelper phy;phy.SetChannel(channel);phy.Set("ChannelSettings",StringValue("{36, 20, BAND_5GHZ, 0}"));phy.Set("TxPowerStart",DoubleValue(20));phy.Set("TxPowerEnd",DoubleValue(20));
 WifiHelper wifi;wifi.SetStandard(WIFI_STANDARD_80211ax);wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager","DataMode",StringValue("HeMcs5"),"ControlMode",StringValue("HeMcs5"));wifi.ConfigHeOptions("GuardInterval",TimeValue(NanoSeconds(800)),"MpduBufferSize",UintegerValue(64));
 WifiMacHelper mac;Ssid ssid("final-uora");mac.SetType("ns3::StaWifiMac","Ssid",SsidValue(ssid),"VO_BlockAckThreshold",UintegerValue(0));auto sd=wifi.Install(phy,mac,stas);
 for(uint32_t i=0;i<n;i++)DynamicCast<WifiNetDevice>(sd.Get(i))->GetMac()->SetAttribute("WaitBeaconTimeout",TimeValue(MilliSeconds(120+2*i)));
 mac.SetMultiUserScheduler("ns3::RrMultiUserScheduler","EnableUlOfdma",BooleanValue(true),"EnableBsrp",BooleanValue(true),"AccessReqInterval",TimeValue(MicroSeconds(2000)),"DelayAccessReqUponAccess",BooleanValue(false),"UseCentral26TonesRus",BooleanValue(false),"NStations",UintegerValue(n),"AccessReqAc",EnumValue(AC_VO),"RuAllocationType",EnumValue(HeRu::RU_26_TONE),"NumRandomAccessRus",UintegerValue((scheduler=="sa"||(learner&&scheduler!="mixw"&&scheduler!="mixc"))?0:(scheduler=="ra5"?5:3)),"UlPsduSize",UintegerValue(1100));
 mac.SetType("ns3::ApWifiMac","Ssid",SsidValue(ssid),"BeaconGeneration",BooleanValue(true),"EnableBeaconJitter",BooleanValue(false),"BsrLifetime",TimeValue(MilliSeconds(80)),"VO_BlockAckThreshold",UintegerValue(0));auto ad=wifi.Install(phy,mac,aps);
 ap=DynamicCast<ApWifiMac>(DynamicCast<WifiNetDevice>(ad.Get(0))->GetMac());auto sched=ap->GetObject<RrMultiUserScheduler>();sched->revisionBacklogPriority=scheduler=="backlog";sched->revisionPollHook=Poll;sched->revisionBasicHook=Basic;ap->revisionReportHook=Report;
 NetDeviceContainer devices;devices.Add(sd);devices.Add(ad);wifi.AssignStreams(devices,100);
 InternetStackHelper internet;internet.Install(stas);internet.Install(aps);Ipv4AddressHelper addresses;addresses.SetBase("10.0.0.0","255.255.255.0");auto si=addresses.Assign(sd);auto ai=addresses.Assign(ad);ArpCache::PopulateArpCache();
 if(per){for(uint32_t i=0;i<n;i++){idx[Mac48Address::ConvertFrom(sd.Get(i)->GetAddress())]=i;srcIp[si.GetAddress(i).Get()]=i;}}
 auto sink=Socket::CreateSocket(aps.Get(0),UdpSocketFactory::GetTypeId());sink->Bind(InetSocketAddress(Ipv4Address::GetAny(),9000));sink->SetRecvCallback(MakeCallback(Receive));
 std::vector<Ptr<Socket>> sources;for(uint32_t i=0;i<n;i++) {auto s=Socket::CreateSocket(stas.Get(i),UdpSocketFactory::GetTypeId());InetSocketAddress dest(ai.GetAddress(0),9000);dest.SetTos(0xc0);s->Connect(dest);sources.push_back(s);}
 std::ifstream input(trace);std::string line;std::getline(input,line);while(std::getline(input,line)) {std::replace(line.begin(),line.end(),',',' ');std::istringstream row(line);uint32_t id,sta;double t;row>>id>>sta>>t;NS_ABORT_MSG_IF(!row||sta>=n,"Invalid trace row");packets.emplace(id,Rec{sta,t});Simulator::Schedule(Seconds(t),Send,sources.at(sta),id);}
 events.open(out+"_events.csv");events<<"event,time_or_hash,source_or_node,tid_or_bytes,size_or_report,isnull_or_basic,selected_or_users,applied,prior\n";phylog.open(out+"_phy.csv");phylog<<"time_ns,node,duration_ns,psdu_bytes,report,basic,users\n";
 for(uint32_t i=0;i<devices.GetN();i++) {auto d=DynamicCast<WifiNetDevice>(devices.Get(i));NS_ABORT_MSG_IF(!d->GetPhy()->TraceConnectWithoutContext("PhyTxPsduBegin",MakeBoundCallback(Tx,i)),"PHY trace missing");d->GetMac()->GetQosTxop(AC_VO)->SetTxopLimit(MicroSeconds(0));}
 for(uint32_t i=0;i<sd.GetN();i++){auto q=DynamicCast<WifiNetDevice>(sd.Get(i))->GetMac()->GetQosTxop(AC_VO);Simulator::Schedule(Seconds(1.10),&QosTxop::StartMuEdcaTimerNow,q,0);}
 Simulator::Schedule(Seconds(1.10),[devices]() {
   for(uint32_t j=0;j<devices.GetN();j++){
    double level=partialCoverage && j<expectedStations && (j%4==0)? -6.0:txDbm;
    if(rings && j<expectedStations){ const double levels[4]={20,20,10,2};level=levels[Ring(j)]; }
    auto phy=DynamicCast<WifiNetDevice>(devices.Get(j))->GetPhy();
    phy->SetAttribute("TxPowerStart",DoubleValue(level));
    phy->SetAttribute("TxPowerEnd",DoubleValue(level));
   }
 });
 Simulator::Schedule(Seconds(1.2),Initial);Simulator::Stop(Seconds(originalStop?1.600001:lastTime));Simulator::Run();
 std::ofstream po(out+"_packets.csv");po<<"id,sta,gen_s,deadline_s,rx_s,initial,send_bytes\n";po<<std::setprecision(12);for(const auto& kv:packets)po<<kv.first<<","<<kv.second.sta<<","<<kv.second.gen<<","<<kv.second.gen+0.08<<","<<kv.second.rx<<","<<kv.second.initial<<","<<kv.second.send<<"\n";
 std::ofstream summary(out+"_summary.json");summary<<"{\"seed\":"<<seed<<",\"arm\":\""<<arm<<"\",\"timing\":\""<<timing<<"\",\"scheduler\":\""<<scheduler<<"\",\"selected_time_s\":"<<std::setprecision(12)<<selectedTime<<",\"associated_at_t0\":"<<associated<<",\"blockack_at_t0\":"<<baReady<<",\"reports\":"<<reports<<",\"selected_reports\":"<<selectedReports<<",\"masked\":"<<masked<<",\"basic_decisions\":"<<decisions<<",\"pending_reports_at_stop\":"<<pending.size()<<"}\n";
 Simulator::Destroy();return 0;
}
