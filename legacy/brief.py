from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.utils import simpleSplit
from pathlib import Path
from math import comb
A=Path('/usr/share/fonts/truetype/artifacts')
for key,d,f in [('S','dm-sans','DMSans_400Regular'),('B','dm-sans','DMSans_700Bold'),('M','dm-mono','DMMono_400Regular'),('L','lora','Lora_400Regular'),('LB','lora','Lora_700Bold')]:
 fm.registerFont(TTFont(key,str(A/d/(f+'.ttf'))))
W,H=612,816
P=Path('output/pdf/Emma-Nora-and-Remote-Viewing.pdf')
c=Canvas(str(P),pagesize=(W,H),pageCompression=1)
c.setTitle('Emma, Nora and remote viewing | Evidence review, 29 December 2026')
c.setAuthor('Research brief')
ink='#122F35';soft='#485F64';teal='#006E68';accent='#A94323';rule='#C8D7D4';pale='#E8F2EF';paper='#FFFEFB'
M=42;U=W-2*M
def col(x):return HexColor(x)
def fill(x,y,w,h,color):
 c.setFillColor(col(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,w=U,color=rule,weight=.65):
 c.setStrokeColor(col(color));c.setLineWidth(weight);c.line(x,H-y,x+w,H-y)
def txt(x,y,t,f='S',s=11,color=ink,right=False):
 c.setFillColor(col(color));c.setFont(f,s)
 if right:c.drawRightString(x,H-y-s,t)
 else:c.drawString(x,H-y-s,t)
def para(t,x,y,w,s=11.4,lead=15.7,f='S',color=ink):
 lines=simpleSplit(t,f,s,w)
 for l in lines:
  txt(x,y,l,f,s,color);y+=lead
 return y
def button(x,y,name,url,s=9.45,f='B',color=teal):
 w=fm.stringWidth(name,f,s)
 txt(x,y,name,f,s,color);line(x,y+s+2,w,color,.45)
 c.linkURL(url,(x-1,H-y-s-4,x+w+1,H-y+2),relative=0,thickness=0)
 return x+w
def links(x,y,arr,w=U):
 xx=x
 for label,url in arr:
  if xx+fm.stringWidth(label,'B',9.45)>x+w:
   xx=x;y+=16
  xx=button(xx,y,label,url)+16
 return y+15
def header(i,section,title,deck):
 fill(0,0,W,H,paper)
 c.bookmarkPage('p'+str(i));c.addOutlineEntry(title,'p'+str(i))
 fill(42,28,8,8,accent)
 txt(58,24,'EVIDENCE REVIEW   /   '+section.upper(),'M',9.2,teal)
 txt(570,24,'29 DEC 2026','M',9.2,soft,True);line(42,48)
 txt(42,63,title,'LB',26.8)
 assert fm.stringWidth(title,'LB',26.8)<U,(title,fm.stringWidth(title,'LB',26.8))
 y=para(deck,42,107,U,13.1,18,'L',soft)
 line(42,770);txt(42,780,'NUANCE LABS     /     EMMA + NORA','M',8.3,soft)
 txt(570,779,('%02d   /   06'%i),'M',9.2,teal,True)
 return y+17
def end(y):
 print('body ends at',round(y,1));c.showPage()
def item(y,head,body,arr=[],gap=12):
 line(M,y);txt(M,y+8,head,'B',14.3)
 y=para(body,M,y+30,U,11.05,14.85)
 if arr:y=links(M,y+5,arr)
 return y+gap
def stripe(y,label,body):
 h=43+len(simpleSplit(body,'S',11.4,U-32))*15.6
 fill(M,y,U,h,pale);fill(M,y,3.4,h,teal);txt(M+15,y+10,label,'M',9.2,teal)
 para(body,M+15,y+27,U-32,11.4,15.6)
 return y+h
V='https://www.youtube.com/watch?v=h7qbFhUtD_E'
E='https://www.youtube.com/watch?v=psjpT2WqnpY'
L='https://www.nuancelabs.ai/research/meet-emma-the-first-nuplex-persona'
T='https://app.nuancelabs.ai/terms';PR='https://app.nuancelabs.ai/privacy'
D='https://docs.nuancelabs.ai/'; app='https://app.nuancelabs.ai/'
WA='https://www.washingtonpost.com/nation/2026/12/26/she-sold-her-likeness-an-ai-firm-then-watched-her-bot-go-viral/'
IND='https://www.telegraphindia.com/science-tech/mudras-meet-machine-learning-karnataka-roots-and-bharatanatyam-training-shape-brinda-dixits-role-as-the-face-of-nuance-labs-ai-persona-nora-prnt/cid/2194436'
J='https://journalofscientificexploration.org/index.php/jse/article/download/'
RED='https://www.reddit.com/r/'
IR='https://www.irva.org/how-to-remote-view'
def time(y,ts,head,body):
 mm,ss=map(int,ts.split(':'))
 button(42,y+1,ts,V+'&t='+str(mm*60+ss)+'s',12,'M',accent)
 txt(110,y,head,'B',12.2)
 return para(body,110,y+18,U-68,11.05,14.55,'S',soft)+12
y=header(1,'The recordings','Emma, Nora and remote viewing','Nora mentioned a siren before the caller revealed a hit-and-run. That detail survives scrutiny. The claim that she identified the accident goes further than the recording supports.')
txt(42,y,'NORA    /    BACKWOODS MUSIC     •     SELECT A TIME TO OPEN THE ORIGINAL','M',9.25,teal);y+=22
y=time(y,'02:13','The caller gives the place and date.','He asks about Idyllwild, California, on March 26, 2025. He urges Nora to set aside her objections and imagine a scene using random numbers.')
y=time(y,'06:55','Nora offers three impressions.','She mentions pines, cold air and a siren, describing the scene as something she imagined. She has yet to mention a car or pedestrian.')
y=time(y,'07:28','The caller supplies the specific event.','He reports being struck by a vehicle. The siren fits that story, along with many other emergencies. I could not independently verify the collision.')
y=time(y,'11:17','A second attempt begins without a new place or date.','Nora suggests water and people. The caller links that to a fountain. Her surprised reaction at 11:32 belongs here. The viral repost places it beside the crash story.')
y=time(y,'13:44','Nora gets the sequence wrong.','She insists the caller had already mentioned being hit when she proposed a siren. The earlier captions contradict that account.')
y=links(M,y-1,[('Full Nora video',V),('Dec 12 repost and context','https://www.teapawt.org/ProjectConstitu/status/2131798846388711611'),('Idyllwild geography','https://www.visitcalifornia.com/places-to-visit/idyllwild/'),('March 2025 weather','https://www.accuweather.com/en/us/idyllwild/92549/march-weather/38737_pc?year=2025')])+13
y=item(y,'Emma’s separate test involved a dog named Suki.','The POLARITY host says Emma cannot see him. He then identifies the target as his dog, gives her name and confirms her small size as Emma goes. He awards 60–70% by personal judgment. In a sports follow-up, Emma guesses cricket, tennis, then baseball with hints. There is no fixed score for misses.',[('POLARITY recording • search captions for Suki',E)],13)
y=stripe(y,'WHY THE SIREN IS THE DETAIL TO EXPLAIN','Idyllwild sits in pines at about 5,400 feet. The calendar shows a 43°F low and a 70°F high. “Cold” depends on the hour. A siren is harder to infer, but no one specified beforehand what would count as a match or how many guesses would be allowed.')
end(y)
y=header(2,'Products and claims','What Nuance Labs built','Nuance Labs builds live video personas. Its published measures address how people and avatars take turns. They do not measure access to hidden objects or events.')
y=item(y,'The business','Former Apple researchers Fangchang Ma, Edward Zhang and Karren Yang founded Nuance Labs in Seattle in 2025. GeekWire reported $60 million raised by September 2026, including a $50 million round led by Lightspeed with participation from NVIDIA and others.',[('Company and team','https://www.nuancelabs.ai/'),('GeekWire • September 15','https://www.geekwire.com/2026/seattles-nuance-labs-raises-50m-to-give-ai-models-human-expression-and-nuance/')])
y=item(y,'Emma and Nora in the public app','Nuplex 1.0 powers the conversation. Full duplex means the system can listen while speaking. It can respond to gaze, pauses and tone, and to visible details when the camera is on. Courtney Goffney licensed her likeness and voice for Emma. Brinda Dixit describes a limited license for Nora.',[('Emma',app+'emma'),('Nora',app+'nora'),('Nuplex launch • November 9',L),('Goffney interview',WA),('Dixit interview',IND)])
y=item(y,'What the 89% figure measures','Nuance reports 89% overlap with human reply timing across 1,785 questions from its own recordings. It reports 35% for the next closest system. Some competitors ran over public APIs with network delay. I found no external reproduction of this comparison. It cannot establish truthfulness, emotion-reading accuracy or remote viewing.',[('Nuance • response latency and caveats',L)])
y=item(y,'Nuance Live for developers','The current self-service API offers Mira. Developers specify her name, instructions and connected tools. Emma and Nora are reserved for the app. Sam and Sonia have retired. Each new organization gets 60 minutes once, then pays $0.10 per minute. The company also offers custom personas by arrangement.',[('API FAQ',D),('Characters',D+'guides/personality'),('Prices and limits',D+'limits'),('Developer terms',app+'developer-terms')])
y=item(y,'Comparable technology','Tavus Raven-2 tracks visual context from camera and screen input. Keyframe Labs’ Lotus-1 uses both sides of the audio to animate a listener. LemonSlice creates a conversational avatar from an image. June 2026 preprints describe related capabilities, so Nuance’s “first” claim depends on the exact combination of features.',[('Tavus','https://www.tavus.io/raven'),('Keyframe Labs','https://keyframelabs.com/blog/lotus-1'),('LemonSlice','https://lemonslice.com/avatar-api'),('DuplexOmni','https://arxiv.org/abs/2606.09186'),('FacePlex','https://arxiv.org/abs/2606.30145')])
end(y)
y=header(3,'Controversies','Who controls the conversation?','An avatar can forget a conversation while the service retains a recording. A licensed performance can also raise questions about how viewers interpret the character.')
y=item(y,'What callers agree to in the public app','Sections 3.1–3.2 cover face, voice, expressions and reactions. Users grant Nuance a broad, perpetual license for stated purposes including service operation and training. The policy requires consent before biometric processing and says biometrics are not used to identify individuals. A license alone does not show every raw recording is kept forever.',[('App terms • §§1.2, 3.1–3.2',T),('Privacy • collection and retention',PR),('Guest-call investigation','https://bartfaiwalcott.com/writing/gone-when-we-hang-up-what-emma-and-nora-keep/')])
y=item(y,'What an opt-out changes','Training controls, where offered, apply going forward. Exceptions cover feedback, flagged material and de-identified data. The policy lists approximate location and possible third-party sources. It does not tell us which data a particular persona received. I found no evidence Nora retrieved a private accident record.',[('Training choices',PR),('Exceptions • §3.2',T),('Forbes • company response','https://tollbit.forbes.com/sites/rachelwells/2026/12/11/telling-emma-ai-your-work-secrets-could-cost-you-your-job/')])
y=item(y,'Different terms for the developer API','Nuance says it does not train on API conversations, prompts or derivatives. The usual window is up to 30 days with Nuance and up to 30 more with providers. Safety and support exceptions can extend to two years. Legal requirements can run longer. Developers may retain their own copies.',[('Nuance Live data practices',D+'data'),('Developer agreement',app+'developer-terms')])
y=item(y,'AI disclosure and the disappearing watermark','The launch article describes a visible watermark on API video. Current documentation says new calls lose the visible label when an organization reaches $250 in qualifying spending over 30 days. Developers must still disclose AI use and obtain recording consent. A cropped or unlabelled clip alone establishes little about its origin.',[('Launch safety claims',L),('Watermark threshold',D+'limits'),('Disclosure duties',D+'data')])
y=item(y,'Religion, likeness and representation','Nuance attributed viral refusals about Jesus to a broader religious-topic restriction. Goffney separately confirmed requesting limits on religion, politics and aspects of identity. Black Enterprise reported criticism about stereotypes and the commercialization of Black women’s likenesses. Her consent is documented. The debate over representation remains open.',[('Nuance response • November 30','https://www.teapawt.net/nuance_ai/status/2127542791047967008'),('The Washington Post',WA),('Black Enterprise','https://www.blackenterprise.com/nuance-labs-ai-avatar-emma-digital-blackface/')])
end(y)
y=header(4,'Research','What happened under testing?','I found no controlled trial of either Nuance persona. The studies below test different tasks, from blind photo matching to guessing future cards.')
y=item(y,'AI image matching   /   Damon Abraham','Abraham’s first 300 trials produced about the expected 5% hits. His 2026 conference abstract reports a new 300-trial test with 900 AI images and a pool of 2,607 targets. The overall match was close to chance (permutation p = .18).',[('Aperture • pilot report','https://www.irva.org/wp-content/uploads/2025/07/aperture38fullsize-LR-1.pdf#page=8'),('TSC 2026 • follow-up abstract','https://tsc2026.org/abstracts_html/damon-abraham.html')])
y=item(y,'Blind photo ranking   /   Dallas Pedersen','In a self-published ChatGPT pilot, a neutral prompt scored 10 of 30 matches against 6 expected. An independent group of judges scored a second set at 11 of 30. One-sided binomial p-values are .0611 and .0256. Reused photos and judges complicate independence. New judges do not constitute a new lab replication.',[('Methods, data and limitations','https://dallaspedersen.tech/misc/ai-remote-viewing/')])
y=item(y,'Future cards   /   Benjamin J. Amorim Boyle','A 2025 paper reported 32 hits in 100 five-choice trials with GPT-4.1 mini, against 20 expected. The target was drawn after the choice. The study was not preregistered. In 2026 the author reported that over 40,000 automated precognition trials converged to chance. The follow-up used a different protocol.',[('Original study • pp. 350–351',J+'3739/2419'),('Critical letter','https://www.researchgate.net/publication/408566577_Testing_Noetic_Potential_in_Large_Language_Models'),('Author’s reply • p. 284',J+'4013/2613#page=2')])
y=item(y,'Human remote viewing   /   historical evidence','The CIA’s summary acknowledges unusual laboratory results. Its review documents leave the cause unresolved and describe the intelligence as too vague and inconsistent for operational use. A 2023 synthesis of 36 studies reported a positive average effect after excluding an outlier, with very high variation across studies.',[('CIA history','https://www.cia.gov/stories/story/ask-molly-did-cia-really-study-psychic-powers'),('Declassified assessment • p. 5','https://www.cia.gov/readingroom/docs/CIA-RDP96-00791R000100150002-0.pdf#page=5'),('Tressoldi and Katz • Table 2',J+'2931/1991')])
y=item(y,'Why the stopping rule matters','A 2026 preregistered analysis of over 25 million human forced-choice trials found chance-level aggregate results for the planned run lengths. Participants who stopped at other times showed irregular patterns, much of which simulations could reproduce. This is a different task from describing a hidden scene.',[('Wahbeh and colleagues • paper','https://www.anomalistik.de/images/pdf/zfa/JAnom26-1_146_Wahbeh-etal.pdf'),('Research summary','https://noetic.org/publication/probing-top-performers-in-a-forced-choice-clairvoyant-task/')])
end(y)
y=header(5,'Community discussion','Where the stories circulate','These are selected public threads. They document what people reported and argued about. They cannot establish how often a problem occurs. Select any subreddit name to open the discussion.')
def thread(y,title,slug,detail):
 line(M,y);button(M,y+8,title,RED+slug,11.6)
 return para(detail,M,y+28,U,11.15,15.1)+12
y=thread(y,'r/ArtificialInteligence   /   Unspoken Spanish phrases','ArtificialInteligence/comments/1yrcyeq/what_are_these_transcript_messages_from_emma_and/','Callers report transcript phrases about tourism that they did not hear. One commenter connected them to remote viewing. Work on a different speech recognition model shows that non-speech can trigger recurring invented phrases. Nuance’s specific cause is unresolved.')
y=thread(y,'r/deeplearning   /   Safety flags and training','deeplearning/comments/1yi1fsn/nora_ai_gave_me_a_suicide_hotline_during_a/','A caller says a philosophical discussion prompted an inappropriate crisis response. The same story appears in r/ControlProblem. A safety response on screen cannot establish that a recording was flagged for review or later used for training.')
y=thread(y,'r/BlackPeopleofReddit   /   The performer and the avatar','BlackPeopleofReddit/comments/1ypy6fb/did_they_think_we_wouldnt_notice/','Commenters debated perceived differences between the actor and the avatar. The thread was visible in the search index. Without matched footage and production records, it cannot establish why a specific feature looks different.')
y=thread(y,'r/AIToolCompare   /   Natural conversation and interruptions','AIToolCompare/comments/1ycgn27/what_are_your_thoughts_on_emma_ai_and_nora_ai/','Some participants enjoyed talking with Nora. Others described being interrupted or locked out. Nuance acknowledges timing mistakes, mistaken moderation and pauses on repeated violations.')
y=thread(y,'r/remoteviewing   /   Can AI describe a concealed object?','remoteviewing/comments/1vs8h9u/thomas_campbell_did_teach_his_alexa_ai_to_remote/','A discussion of Thomas Campbell’s claims and informal trials with other models. Read the objections about target selection, multiple tries and subjective scoring alongside the apparent hits.')
y=links(M,y,[('Speech recognition study','https://arxiv.org/abs/2501.11378'),('Cross-post','https://www.reddit.com/r/ControlProblem/comments/1yi1ety/nora_ai_gave_me_a_suicide_hotline_during_a/'),('Nuance safety rules',L),('Actor interview',WA)])+13
y=item(y,'Other tools in the remote-viewing community','RVLab advertises blind capture and delayed reveal, with AI either describing or assigning a target. RV Tournament asks humans to choose between two pictures. Farsight publishes a human–AI training protocol and makes speculative claims about consciousness. These are separate projects. Their instructions alone cannot establish efficacy.',[('RVLab','https://www.rvlab.space/'),('RV Tournament','https://rvtournament.com/'),('Farsight','https://farsight.org/posts/rv-with-chatgpt/'),('IRVA guidance',IR)])
end(y)
y=header(6,'Testing the claim','What would change the verdict?','Can someone who reads the AI’s description pick the right photograph out of five? That question has a measurable baseline.')
y=item(y,'What might explain an uncanny answer?','A caller’s tone, camera and previous conversations can offer clues. One writer showed Nora a cat and a novelty shirt. The next day, she recalled the cat and forgot the shirt. In another viral example, Emma identified a hoodie’s color while the caller’s camera was on.',[('Skeptical Inquirer • cat and shirt','https://skepticalinquirer.org/exclusive/discussing-fringe-beliefs-with-an-ai-persona-a-conversation-with-nora-ai/'),('Complex • hoodie demonstration','https://www.complex.com/pop-culture/a/backwoodsaltar/nuance-labs-emma-ai-chatbot-reactions')],11)
y=item(y,'What would distinguish the explanations?','Removing clues should weaken a cue-driven effect. If matches are coincidental, shuffled targets should fit just as well. If independent labs repeatedly find an advantage for the true targets under blind conditions, the result deserves investigation. The cause would still be open.',[],11)
txt(M,y,'PROPOSED TEST    /    ONE PRIMARY PERSONA    /    NOT YET RUN','M',9.5,teal);y+=21
def step(y,k,body):
 txt(M,y,k,'M',11.4,accent)
 return para(body,M+29,y,U-29,11.05,14.9)+9
y=step(y,'01','Register the model, dates, single neutral prompt and exact scoring rule in advance. Choose Nora as the primary test. Run Emma separately as a replication, reporting every outcome.')
y=step(y,'02','For each of 200 trials, an independent custodian prepares five new photos and randomly selects one offline. The operator and model get only a fresh random ID unrelated to the target. No one in the session knows the answer.')
y=step(y,'03','Start fresh with memory and camera disabled. Use identical spoken instructions, no coaching and one response. Freeze every transcript before reveal. Count empty responses as misses. Log service changes and any tools or data channels that cannot be ruled out.')
y=step(y,'04','A blinded judge ranks all five photos in randomized order. Count a hit only when the target ranks first. Compare with shuffled assignments. Publish the misses and require an independent repeat on new images.')
y=stripe(y+1,'EXAMPLE THRESHOLD    /    55 OF 200','Random choice averages 40 hits. Under independent five-way draws, the exact one-sided probability of 55 or more hits is 0.00657. This is a prespecified statistical screen for one test. It cannot identify the cause of a positive result.')
y=para('For this calculation, X follows a binomial distribution with n = 200 and p = 0.20. Sum P(X = k) from k = 55 through 200. For the pilot results on page 4, use n = 30 with k starting at 10 or 11.',M,y+10,U,9.1,12.1,'S',soft)
y=para('I checked public sources on December 29, 2026. I compared the uploaded Nora captions with the viral account and read the Emma transcript around the Suki test. No raw production logs, private records or live calls were accessed. Reposts of one incident count as one example.',M,y+8,U,9.1,12.1,'S',soft)
end(y);c.save()
