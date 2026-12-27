"""Typeset the fixed 2013 case study after analyze.py."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
import pandas as pd
import numpy as np
from pathlib import Path

c=Canvas('Arrival-review.pdf',pagesize=(595,842))
c.setTitle('Which flights need an arrival review? | AE5004')
navy='#112F48'
teal='#00776F'
red='#B24523'
gray='#455F71'
pale='#EAF3F4'
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x,842-y-h,w,h,fill=1,stroke=0)
def label(x,y,t,size=11,color=navy,bold=False):
    font='Helvetica-Bold' if bold else 'Helvetica'
    assert x+c.stringWidth(t,font,size)<588,t
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    c.drawString(x,842-y,t)
def page(i,k,title):
    global y
    if i>1:
        print(i-1,y)
        assert y<=804
        c.showPage()
    box(0,0,595,7,teal)
    label(44,42,'AE5004    /    FLIGHT OPERATIONS                                      NYC    /    2013',10,teal,True)
    label(44,88,title,24,navy,True)
    label(44,116,k.upper(),10,red,True)
    box(44,795,506,1,pale)
    label(44,816,'INSTITUT TEKNOLOGI BANDUNG     /     AEROSPACE DATA ANALYTICS',9,gray)
    label(515,816,f'{i:02}   /   07',9,teal,True)
    y=147
def para(t):
    global y
    for line in simpleSplit(t,'Helvetica',11.5,502):
        label(44,y,line,11.5)
        y+=16
    y+=12
def head(t):
    global y
    label(44,y+6,t,14,teal,True)
    y+=29
def table(rows,xs):
    global y
    for i,row in enumerate(rows):
        box(44,y-14,506,23,navy if not i else (pale if i%2 else '#F6F9FA'))
        for x,v in zip(xs,row):
            label(x,y+1,str(v),10,'#FFFFFF' if not i else navy,not i)
        y+=23
    y+=15
def bars(names,values,limit,cut=99):
    global y
    for i,(name,v) in enumerate(zip(names,values)):
        label(44,y,name,10)
        box(169,y-10,305,11,pale)
        box(169,y-10,305*v/limit,11,teal if i<cut else red)
        label(490,y,f'{v:.1%}',10,navy,True)
        y+=21
    y+=12
scores=pd.read_csv('scores.csv')
test=scores.query("period=='Test'").set_index('rule')
assert list(test.tp)==[12800,13193,13197]
s=pd.read_csv('flights.csv.gz').dropna(subset=['dep_delay','arr_delay']).query('month<=7')
page(1,'Decision brief    /    Ground operations','Which flights need an arrival review?')
para('A destination support desk has limited time to check connections, gate conflicts and passenger notifications. At gate departure in New York, which flights should the desk review for an arrival at least 15 minutes behind schedule?')
box(44,y-9,506,94,pale)
for x,v,t in [(56,'82,609','test flights'),(221,'12,800','late arrivals flagged'),(392,'19.6%','review workload')]:
    label(x,y+31,v,25,teal,True)
    label(x,y+57,t,11,gray)
y+=116
head('Pilot a 15-minute departure trigger')
para('Flag flights leaving the gate at least 15 minutes late. In October–December 2013 this rule caught 67.5% of late arrivals. Of every 100 flags, about 79 were correct. A trained classifier caught 397 more late flights but sent 1,154 additional cases to the desk.')
para('The trigger fits a planning allowance of 20 reviews per 100 flights across the quarter. It exceeded that rate on 34 of 92 days. Use it to prompt human checks, with a separate surge plan for disrupted days. A missing alert cannot certify an on-time arrival.')
head('Why departure information could help')
para('Rebollo and Balakrishnan [1] studied how delay patterns across the US air transport network inform prediction. A local desk has a narrower question. Once a flight leaves the gate, how much does knowing the airport, time and distance add to the delay already observed?')
para('Arrival delay equals departure delay plus actual gate-to-gate duration minus scheduled duration. Shorter taxi or flight times can absorb an initial delay. Congestion can also turn an early departure into a late arrival. This accounting identity motivates the baseline.')
head('Scope and objective')
para('Maximize the fraction of late arrivals identified within an assumed average workload. Each review counts equally. The 20% allowance is a scenario for comparing policies, with no claim about actual airline staffing. The analysis measures detection, with no observed intervention or passenger savings.')
page(2,'Data acquisition    /    Quality controls','From scheduled flights to usable records')
para('The nycflights13 collection [2] packages US Bureau of Transportation Statistics records for 2013 departures from Newark (EWR), Kennedy (JFK) and LaGuardia (LGA). We used the BYU CSV distribution [3]. Each row is a scheduled flight record. All months and all three origins enter the analysis.')
table([['Selection step','Rows','Treatment'],['Source file','336,776','No exact duplicate rows'],['Missing departure delay','8,255','No usable trigger'],['Further missing arrival delay','1,175','No outcome to score'],['Complete cases','327,346','97.2% retained']],[54,270,348])
para('An unknown arrival is never assigned to the on-time class. Cancellations and diversions can be unusually disruptive, so this selection may understate the total support burden. In service, route these cases separately. Completion is unknown at departure.')
head('What the desk knows when it scores a flight')
table([['Field','Unit or coding','Role'],['Departure delay','Minutes, -43 to 1,301','Observed at gate exit'],['Route distance','80 to 4,983 miles','Trip length'],['Scheduled departure hour','Local hour, 0 to 23 allowed','Traffic period'],['Scheduled weekday','Monday 0 to Sunday 6','Weekly demand cycle'],['Origin','Three binary indicators','Airport context'],['Arrival delay','Minutes, -86 to 1,272','Target only, late if >= 15']],[54,224,405])
para('We checked dates, positive distances, origin codes and agreement of scheduled HHMM with hour and minute. Signed delays preserve early flights and avoid subtracting local clocks across time zones. No model input remained missing. Unused tail numbers need no imputation.')
para('We excluded arrival timestamps, actual airborne duration and all other post-departure measurements. Trees split on ordered values without standardization. Large disruptions are operationally relevant, so we retained extremes and examined their frequency.')
page(3,'Descriptive and diagnostic analysis    /    January–July','A short delay leaves room for recovery')
head('Arrival delay in minutes   /   share of 188,971 flights')
p=pd.cut(s.arr_delay,[-np.inf,-16,-1,14,29,59,119,np.inf]).value_counts(normalize=True,sort=False)
bars(['16+ early','1–15 early','0–14 late','15–29 late','30–59 late','60–119 late','120+ late'],p,.30,3)
para('Half arrived at least four minutes early, yet the mean was 9.4 minutes late. The middle half ranged from -16 to +17 minutes, with a standard deviation of 47.9 minutes. The 95th percentile reached 102 minutes. A long right tail includes 2,714 delays over three hours.')
head('Percentage arriving at least 15 minutes late')
table([['Departure delay','Flights','All','Before noon','Noon onward'],['Early','101,695','6.1%','5.6%','6.5%'],['0–14 min','41,451','16.6%','14.4%','17.9%'],['15–29 min','13,754','49.6%','48.2%','50.1%'],['30–59 min','13,972','88.7%','89.0%','88.6%'],['60+ min','18,099','99.9%','99.8%','99.9%']],[54,185,270,336,450])
para('At 15–29 minutes behind schedule, about half the flights recovered enough to avoid a late label. At 30–59 minutes, nearly nine in ten arrived late. Within the 0–14 band, afternoon and evening flights had 3.5 percentage points higher risk than morning flights. Above 30 minutes the time contrast largely disappeared.')
para('Overall rates were 29.0% at EWR, 25.9% at JFK and 24.6% at LGA. These unadjusted differences may reflect route mix, weather or schedule padding. They do not establish that switching airports or departure times would prevent delays.')
page(4,'Prediction    /    Validation design','Test the value of extra information')
head('Keep future months out of training')
table([['Period','Flights','Late','Purpose'],['Jan–Jul','188,971','26.6%','Learn the model and inspect patterns'],['Aug–Sep','55,766','19.3%','Choose alert thresholds'],['Oct–Dec','82,609','23.0%','Evaluate frozen rules once selected']],[54,155,243,307])
para('We split by scheduled date to approximate forward use. Routes may repeat across months, as expected at the same airports. With 50,350 positive training examples and 18,972 test events, aggregate comparisons have substantial support. Shared disruptions reduce independence. A single year cannot establish performance in a new operating regime.')
head('Three policies for the same desk')
para('Standard. Alert when departure delay reaches 15 minutes. This assumes that the schedule deficit persists to arrival. It needs only one real-time field and mirrors the target threshold.')
para('Tuned. Search integer departure thresholds from -10 through 60 minutes. This checks whether a different cutoff alone can explain any advantage of the classifier.')
para('Model. Fit 100 histogram gradient boosting iterations with at most 15 leaves per tree, learning rate 0.1 and minimum leaf size 100. Sequential trees can represent the steep change in risk and interactions with time of day. We use binary log loss and the observed class mix. The risk score ranks cases. Its probability calibration remains unverified.')
head('How the thresholds were chosen')
para('For model scores from 0.01 to 1.00 in steps of 0.01 and for the tuned rule, retain candidates flagging at most 20% of validation flights. Maximize recall, breaking ties by precision. No test labels enter training or cutoff selection.')
table([['Validation rule','Threshold','Flagged','Precision','Recall'],['Standard','15 min','18.69%','74.67%','72.19%'],['Tuned','13 min','19.97%','71.41%','73.80%'],['Model','0.29','19.97%','71.75%','74.15%']],[54,185,280,372,470])
page(5,'Independent evaluation    /    October–December','Four extra detections at similar workload')
para('Of 82,609 held-out flights, 18,972 arrived late. Always predicting on time would be 77% accurate while missing every late arrival. Precision and recall expose this imbalance.')
head('Confusion counts by policy')
table([['Rule','True alerts','False alerts','Missed late','Correct quiet']]+[[k,*[f'{int(r[j]):,}' for j in ['tp','fp','fn','tn']]] for k,r in test.iterrows()],[54,148,247,350,446])
table([['Rule','Flagged','Precision','Recall','F1','Avg. precision']]+[[k,*[f'{r[j]:.2%}' for j in ['load','precision','recall','f1','ap']]] for k,r in test.iterrows()],[54,140,222,307,379,454])
para('Precision is the fraction of alerts that were late. Recall measures the share of late flights caught. F1 is their harmonic mean. Average precision summarizes ranking across thresholds using raw delay or model score. Both delay rules share a ranking.')
head('Does the model justify its added complexity?')
para('Compared with the tuned rule, the classifier gained four true alerts and avoided 48 false alerts. Its recall advantage was 0.02 percentage points. Resampling 92 whole test days in pairs across policies 3,000 times gives a 95% percentile interval of -0.42 to +0.44 points for the difference. The data leave the direction uncertain.')
para('The bootstrap preserves flights sharing a day, but consecutive storm days may still be linked. It conditions on the fitted model and chosen cutoffs. The model gained 15 and 22 detections in October and November, then lost 33 in December relative to the tuned rule.')
head('What the errors mean for operations')
para('The standard rule missed 6,172 late arrivals and generated 3,375 unnecessary checks. This is useful only for prioritizing optional reviews. Continue monitoring updated arrival estimates on every flight. Do not use a quiet prediction to release a gate or cancel assistance.')
page(6,'Recommendation    /    Capacity and replication','Plan for December demand')
head('Monthly share flagged   /   20% planning allowance')
bars(['Oct  ·  standard','Oct  ·  model','Nov  ·  standard','Nov  ·  model','Dec  ·  standard','Dec  ·  model'],scores.query("period in ['Oct','Nov','Dec'] and rule!='Tuned'").load,.32,4)
para('In December the standard rule generated 7,706 alerts against a planning allowance of 5,404. Even the simpler trigger needed 2,302 additional reviews. The model exceeded the daily allowance on 37 days during the quarter and peaked at 491 alerts in one day.')
head('Pilot conditions and trade-offs')
para('With a 20% quarterly allowance, pilot the standard rule in parallel with existing operations. If capacity rises to 21%, the classifier fits the quarter at 20.98%. Relative to standard, each additional late flight found costs about 2.9 extra reviews. Of 1,154 additional alerts, 757 were additional false alarms on balance.')
para('For a strict daily limit, none of the fixed triggers guarantees compliance. Queue excess cases for supervisor triage and track unreviewed alerts. Before rollout, replay current schedules including cancellations, measure handling time and check weekly load and recall by airport. Revalidate after seasonal changes. Any cap on actions needs fresh evaluation.')
head('Sources and reproducibility')
para('[1] J. J. Rebollo and H. Balakrishnan (2014). Characterization and prediction of air traffic delays. Transportation Research Part C, 44, 231–241.')
para('[2] H. Wickham et al. nycflights13, flights documentation and BTS attribution. github.com/tidyverse/nycflights13/blob/main/R/flights.R')
para('[3] BYU Data Science. data4python4ds, data-raw/flights/flights.csv. The accompanying README gives the full download URL, file check and commands. See contributions.txt for the group record.')
print(6,y)
assert y<=804
page(7,'Group record    /    AE5004','Proposed group contributions')
record=Path('contributions.txt').read_text().strip().split('\n\n')
rows=[line.split(' | ') for line in record[1].splitlines()]
assert sum(int(row[2].rstrip('%')) for row in rows[1:])==100
table(rows,[50,114,252,296])
para(record[2])
head('Preparation disclosure')
para(record[3])
c.save()
