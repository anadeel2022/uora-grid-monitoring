// Independent replay of the policy states and the selected set. C++17, libstdc++.
#include <iostream>
#include <sstream>
#include <fstream>
#include <cmath>
#include <algorithm>
#include <random>
#include <vector>
#include <set>
#include <limits>
#include <string>
#include <stdexcept>
using namespace std;
void ensure(bool good, const string& why){if(!good)throw runtime_error(why);}
bool close(double a,double b){return a==b||fabs(a-b)<1e-10;}
vector<string> split(string s,char c){
    vector<string> a;string t;istringstream g(s);
    while(getline(g,t,c))a.push_back(t);return a;
}
int main(){
    ifstream in("profiles.csv");
    string line;getline(in,line);
    ofstream out("analysis/learner_checks.csv");
    out<<"case,seed,rule,complete_rounds,polls,feedback_slots,positive,unique_stations,min_pulls,max_pulls\n";
    int rows=0,total=0;
    while(getline(in,line)){
        auto z=split(line,',');
        int n=stoi(z[2]),seed=stoi(z[3]);
        for(string r:{"cucb","binary","range","cts"}){
            auto base="raw/"+z[0]+"_"+z[1]+"_"+r+"_A_";
            vector<int> N(n);vector<double> sums(n),score(n);
            mt19937 engine(seed+11317);
            ifstream file(base+"learning.csv"),phy(base+"phy.csv");
            ensure(bool(file)&&bool(phy),base+" missing data");
            vector<set<int>> polls;
            getline(phy,line);
            while(getline(phy,line)){
                auto x=split(line,',');
                if(stoi(x[1])==n&&x[4]=="1"){
                    set<int> ur;
                    for(auto a:split(x.at(6),';'))ur.insert(stoi(a));
                    ensure(ur.size()==9,base+" poll size");
                    polls.push_back(ur);
                }
            }
            int k=0,pos=0;
            getline(file,line);
            while(getline(file,line)){
                ++k;
                for(int j=0;j<n;j++){
                    if(r=="cts"){
                        gamma_distribution<double> g1(1+sums[j]),g2(1+N[j]-sums[j]);
                        double a=g1(engine),b=g2(engine);
                        score[j]=a/(a+b);
                    }else score[j]=(N[j]==0)?numeric_limits<double>::infinity():sums[j]/N[j]+
                        (r=="binary"?.5:2.5)*sqrt(2.*log(k)/N[j]);
                }
                auto ranked=score;sort(ranked.begin(),ranked.end(),greater<double>());
                set<int> used;
                for(int slot=0;slot<9;slot++){
                    if(slot>0)ensure(bool(getline(file,line)),base+" truncated");
                    auto f=split(line,',');
                    int id=stoi(f[2]),code=stoi(f[3]);
                    ensure(stoi(f[1])==k&&id>=0&&id<n&&stoi(f[4])==N[id],base+" counter");
                    ensure(used.insert(id).second,base+" duplicate");
                    double b=(code==254?1.:min(1.,(256.*code)/(r=="range"?64768.:1100.)));
                    double reward=r=="binary"?double(code>0):n*b/(n+N[id]);
                    ensure(close(stod(f[5]),reward),base+" feedback");
                    ensure(close(stod(f[6]),score[id])&&score[id]+1e-10>=ranked[8],base+" rank");
                    N[id]++;sums[id]+=reward;pos+=(code>0);
                }
                ensure(used==polls.at(k-1),base+" on-air set");
            }
            ensure(k>0 && polls.size()>=size_t(k) && polls.size()<=size_t(k+1),base+" count");
            out<<z[0]<<","<<seed<<","<<r<<","<<k<<","<<polls.size()<<","<<9*k<<","<<pos<<","<<count_if(N.begin(),N.end(),[](int q){return q>0;})<<","<<*min_element(N.begin(),N.end())<<","<<*max_element(N.begin(),N.end())<<"\n";
            ++rows;total+=k;
        }
    }
    ensure(rows==192,"unexpected count");cout<<rows<<" bandit runs, "<<total<<" completed decision sets verified\n";
}
