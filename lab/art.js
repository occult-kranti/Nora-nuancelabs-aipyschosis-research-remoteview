// Original vector stimuli. All coordinates use a 360 x 240 artboard. No external resources.
const artNames = Object.freeze({
  food:['Citrus tart','Ramen bowl','Berry pancakes','Cheeseburger','Sushi board'],
  trees:['Alpine fir','Savanna acacia','Cherry blossom','Coastal palm','Weeping willow'],
  architecture:['Lighthouse','Pagoda','Greek temple','Windmill','Suspension bridge'],
  scene:['Desert dunes','Glacier valley','Erupting volcano','City at night','Forest waterfall'],
  motion:['Rising balloon','Sailing boat','Steam train','Meteor shower','Ferris wheel']
});

function renderCard(item,t=0) {
  const {category:cat,variant:v,seed}=item;
  if(!Object.hasOwn(artNames,cat)||!Number.isInteger(v)||v<0||v>4||!Number.isInteger(seed)||!Number.isFinite(t)) throw Error('Invalid stimulus');
  const PI=Math.PI, tau=2*PI, sin=Math.sin, cos=Math.cos, cycle=x=>x-Math.floor(x);
  t=cycle(t);
  let state=(seed ^ Math.imul(v+1,0x6d2b79f5) ^ Math.imul(cat.charCodeAt(0),31337))>>>0;
  function rng(){let z=state=(state+0x6d2b79f5)>>>0; z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return ((z^(z>>>14))>>>0)/4294967296}
  const r=(a,b)=>a+(b-a)*rng(),pick=a=>a[Math.floor(rng()*a.length)];
  const ink='#153c41',white='#ffefd0',ivory='#fff9e6',terra='#c74a32',orange='#f28d39',gold='#ffce60',pink='#f89a82',red='#9f3431',pine='#154e45',leaf='#4e9166',lime='#abd168',sky='#acd8ce',sea='#317b82',deep='#193852',blue='#477990';
  const paper=pick(['#fff1cf','#ffebbc','#fff3d9']), accent=pick([terra,'#be4230','#cf5139','#da7137','#b84b4b']);
  const F=(z)=>+z.toFixed(2);
  let b='';
  function rep(n,cb){for(let i=0;i<n;i++)cb(i)}
  function g(x,y,s=1,a=0,f=1){b+='<g transform="translate('+F(x)+' '+F(y)+') rotate('+F(a)+') scale('+F(s*f)+' '+F(s)+')">'}
  function end(){b+='</g>'}
  function p(d,c,stroke='none',w=1){b+='<path d="'+d+'" fill="'+c+'" stroke="'+stroke+'" stroke-width="'+w+'"/>'}
  function l(d,c,w=1){p(d,'none',c,w)}
  function e(x,y,rx,ry,c,stroke='none',w=1){b+='<ellipse cx="'+F(x)+'" cy="'+F(y)+'" rx="'+F(rx)+'" ry="'+F(ry)+'" fill="'+c+'" stroke="'+stroke+'" stroke-width="'+w+'"/>'}
  function o(x,y,s,c,stroke='none',w=1){e(x,y,s,s,c,stroke,w)}
  function q(x,y,w,h,c,rr=0){b+='<rect x="'+F(x)+'" y="'+F(y)+'" width="'+F(w)+'" height="'+F(h)+'" rx="'+rr+'" fill="'+c+'"/>'}
  function fade(alpha,cb){b+='<g opacity="'+alpha+'">';cb();end()}
  function line(x1,y1,x2,y2,c,w=1){l('M'+F(x1)+' '+F(y1)+'L'+F(x2)+' '+F(y2),c,w)}
  function patch(x,y,s,c,a=0){g(x,y,s,a);p('M0 0 Q6 -13 21 -4 Q15 5 0 0',c);end()}
  function rays(x,y,rad,c,n=12){rep(n,i=>{g(x,y,1,i*360/n);line(rad+4,0,rad+9,0,c,1.4);end()})}
  function cloud(x,y,z,c=white){
    g(x,y,z);p('M-42 0 Q-40 -8 -28 -7 Q-24 -18 -10 -14 Q1 -32 16 -12 Q30 -12 30 -6 Q40 -5 44 0Z',c);end();
  }
  function bird(x,y,z,c=ink){g(x,y,z);l('M-8 -3 Q-2 -3 0 1 Q2 -3 8 -5',c,1.5);end()}
  function daylight(c=sky,sun=gold,side=0){
    q(0,0,360,240,c);
    let x=r(side?252:44,side?312:106),y=r(40,82),s=r(19,33);
    o(x,y,s,sun);
    if(rng()>.5)rays(x,y,s,sun,17);
    fade(.82,()=>rep(5,i=>cloud(r(5,345),r(20,110),r(.32,.91),white)));
    fade(.36,()=>rep(20,i=>q(r(-10,340),r(12,119),r(5,49),r(.6,1.7),ivory,1)));
  }
  function stars(){
    q(0,0,360,240,pick(['#1c3654','#193754','#293853','#20324b']));
    rep(78,i=>{let x=r(0,360),y=r(0,150);o(x,y,r(.3,1.3),paper);if(i%11===0){line(x-3,y,x+3,y,paper,.65);line(x,y-3,x,y+3,paper,.65)}});
  }
  function mountain(x,y,z,c,snow=white){
    g(x,y,z);p('M-100 79 L-26 18 -17 20 0 0 43 38 58 40 100 79Z',c);
    fade(.33,()=>p('M0 0 L43 38 58 40 100 79 0 79 17 50 -5 57 11 31Z',ink));
    if(snow)p('M-42 31 L-26 18 -17 20 0 0 39 35 16 24 11 32 -4 17 -13 34 -21 26Z',snow);end();
  }
  function hills(y,c1,c2){
    g(0,y);p('M-1 1 Q53 -48 124 -13 T240 -16 Q292 -43 361 -14 V245 H-1Z',c1);
    p('M-1 23 Q93 -13 189 19 T361 0 V245 H-1Z',c2);end();
  }
  function water(y,c=sea, shine=white){
    q(0,y,360,240-y,c);
    fade(.55,()=>rep(64,i=>q(r(-20,352),r(y+3,241),r(4,32),r(.65,2.15),pick([shine,sky,ink]),1)));
  }
  function fir(x,y,z,c=pine,detail=false){
    g(x,y,z);q(-2,-31,4,31,ink);p('M0 -97 L-16 -60 -8 -63 -25 -35 -15 -39 -31 -13 -7 -15 0 -12 30 -15 14 -40 24 -36 9 -64 16 -60Z',c);
    if(detail){p('M0 -96L-4 -69 -16 -60 -8 -63 -25 -35 -15 -39 -31 -13 -6 -20 0 -15 0 -52 15 -41 2 -57Z',leaf);
      l('M0 -73V-10 M0 -23L17 -30 M0 -46L-11 -51 M0 -34L-14 -41',ink,1.35);
      p('M-14 -64L0 -98 9 -78 3 -80 -1 -73 -4 -79Z',white)}
    end();
  }
  function forest(y,z,c){rep(21,i=>fir(i*18+r(-5,5),y+r(-3,5),z*r(.48,1.15),c))}
  function grass(x,y,z,c){g(x,y,z);p('M0 0Q1 -9 -9 -17 Q0 -13 3 -5 Q2 -16 6 -23 L6 -7 Q11 -18 19 -15 Q10 -11 8 0Z',c);end()}
  function sprigs(y,c){rep(20,i=>grass(r(0,360),r(y,243),r(.22,.78),c))}
  function plate(){
    e(182,152,132,51,'#966749');e(180,144,134,52,paper,ink,3);
    e(180,141,124,45,white,sea,3);e(180,141,114,37,'#f1ce99',ink,1.2)
  }
  function berry(x,y,z,c){o(x,y,z,c,ink,.85);o(x-z*.28,y-z*.36,z*.22,white)}
  function herb(x,y,z){rep(3,i=>patch(x,y,z,pick([pine,leaf,lime]),-60+i*65))}
  function citrus(x,y,z,c){
    g(x,y,z);o(0,0,23,c,ink,1.45);o(0,0,19,ivory);
    rep(8,i=>{g(0,0,1,i*45);p('M2 1L17 1Q17 7 13 11Z',c);end()});end()
  }
  if(cat==='food'){
    const bg=pick(['#e8b57b','#eca485','#95c8b5','#83b7bb','#f2d582']);
    q(0,0,360,240,bg);
    fade(.25,()=>{rep(13,i=>q(0,i*21+5,360,2,white));rep(17,i=>q(i*23,0,2,240,white))});
    g(52,133,1,r(-20,17));q(-46,-92,112,200,paper,3);q(-34,-92,5,200,accent);q(-24,-92,2,200,accent);end();
    rep(18,i=>{o(pick([r(8,58),r(301,352)]),r(8,230),r(.7,1.8),pick([red,white,ink]))});
    if(v===0){
      g(180+r(-8,8),119,r(.96,1.05),r(-28,28));
      e(2,10,113,106,'#966749');o(0,0,109,ivory,ink,2);o(0,0,101,paper,sea,3);
      rep(32,i=>o(83*cos(i*tau/32),83*sin(i*tau/32),10,'#bc6027',ink,1.6));
      o(0,0,84,orange);o(0,0,77,'#ffda6f',red,1.5);o(0,0,72,'#f8e4a4');
      rep(9,i=>citrus(54*cos(i*tau/9),54*sin(i*tau/9),.9,[orange,accent,'#ecac24'][i%3]));
      rep(14,i=>berry(r(-24,24),r(-24,24),r(5,9),pick([blue,red,terra])));
      rep(5,i=>herb(31*cos(i*tau/5),31*sin(i*tau/5),.7));end()
    }else if(v===1){
      g(180+r(-12,12),119,1,r(-9,9));e(0,10,108,102,'#986b49');o(0,0,106,ink);o(0,0,100,white);o(0,0,94,sea);o(0,0,87,'#c76931',ink,2);
      rep(9,i=>{g(0,0,1,i*40);l('M-38 -35 Q-59 -76 -17 -73 T13 -48 T57 -32',gold,4);end()});
      rep(2,i=>{g(32+i*19,-42,.92,10+20*i);q(-18,-30,36,60,pine,3);rep(7,j=>line(-13+4*j,-24,-13+4*j,24,leaf,1));end()});
      rep(2,i=>{g(-40+14*i,-24+i*54,.96,-30+57*i);e(0,0,28,23,ivory,red,1.5);o(3,0,13,orange);o(5,-2,9,gold);end()});
      rep(20,i=>o(r(-8,45),r(-14,39),r(2.5,5),lime,pine,1.8));
      rep(2,i=>{line(-4,75+i*9,131,5+i*13,ink,7);line(-4,75+i*9,131,5+i*13,terra,4)});end()
    }else if(v===2){
      plate();g(180+r(-7,7),144);
      rep(5,i=>{let x=r(-5,5),y=-15*i;e(x,y,93,30,'#a04a25',ink,2.4);e(x,y-7,93,29,'#ffc967',ink,1.6);e(x,y-8,85,24,'#e08637')});
      p('M-68 -70Q-72 -82 -15 -88T61 -80 Q88 -71 69 -53 Q61 -50 65 -8 Q60 2 54 -6 L51 -41 Q46 -52 39 -39 L35 -23 Q24 -14 22 -27 L20 -40 Q-5 -41 -30 -47 Q-63 -56 -68 -70Z','#a74423');
      p('M-30 -75L-1 -89 31 -74 26 -65 -2 -55 -30 -68Z',gold,red,1.4);p('M-30 -75L-1 -89 31 -74 -2 -62Z',ivory);
      rep(12,i=>berry(r(-87,-24),r(-82,-59),r(5,10),pick([blue,red])));herb(-53,-83,1);end()
    }else if(v===3){
      plate();g(178+r(-7,7),122,r(.91,1.03),r(-4,4));
      q(-100,15,200,40,'#c66531',19);q(-99,15,198,31,'#f6a547',15);
      rep(9,i=>e(-93+23*i,14+r(-3,3),21,10,leaf,pine,2));q(-105,-17,210,31,'#65362b',13);
      rep(24,i=>line(r(-92,92),r(-10,7),r(-90,90),r(-10,7),'#854431',1));
      p('M-103 -19H103L78 -3 49 -6 19 13 -32 -6 -73 5Z',gold,ink,2);
      q(-100,-31,198,15,terra,6);rep(9,i=>e(-94+23*i,-32+r(-3,4),22,9,lime,pine,1.7));
      p('M-103 -36 Q-101 -89 -8 -90 Q91 -93 103 -36 Q32 -24 -103 -36Z','#e8953e',ink,2);
      p('M-96 -43 Q-89 -84 -7 -86 Q77 -87 97 -45 Q18 -54 -96 -43Z','#fdbe5c');
      rep(26,i=>e(r(-68,68),r(-70,-45),3.5,1.6,white));end()
    }else{
      g(181,119,1,r(-16,-6));q(-124,-80,256,171,ink,18);q(-128,-86,256,166,'#43565a',14);q(-117,-76,234,146,'#183e45',11);
      rep(3,i=>{g(-70+70*i,-28,.95,-8);q(-29,-17,58,45,white,14);q(-32,-26,64,39,i===1?terra:pink,11);
        rep(4,j=>line(-28+j*14,5,-18+j*14,-20,'#ffe5b2',4));end()});
      rep(4,i=>{o(-82+i*46,37,21,ink);o(-82+i*46,36,17,paper);o(-82+i*46,36,9,orange);patch(-85+i*46,37,.52,pine,23)});
      herb(77,41,1);o(88,34,13,lime);end()
    }
  }else if(cat==='trees'){
    const x=r(137,219),y=r(206,219);
    if(v===0){
      daylight(pick([sky,'#9ec5d6','#aac4d6']),paper,1);
      mountain(66,49,1.38,blue);mountain(304,65,1.2,sea);hills(155,sky,white);forest(159,.58,sea);forest(181,.55,pine);
      e(x+5,y,63,7,'#99b8ac');fir(x,y,2.09,pine,true);fir(x-81,y-9,.8,pine,true);fir(x+88,y-5,1.04,pine,true);
      rep(18,i=>e(r(2,358),r(214,240),r(1,13),1.1,sea))
    }else if(v===1||v===2){
      const blossom=v===2;
      daylight(blossom?sky:'#ffc167',blossom?ivory:'#fff196',1);
      if(blossom)mountain(271,76,1.18,blue);
      hills(155,blossom?sea:terra,blossom?leaf:'#c67534');
      if(blossom)water(170,blue);
      hills(191,blossom?'#80a263':'#a35a2e',blossom?pine:'#633f33');
      g(x,y,1,0,pick([-1,1]));
      p('M-35 0 Q0 -8 -7 -51 L-27 -91 -23 -106 5 -76 14 -112 17 -92 6 -62 Q5 -14 34 1Z','#583b2e',ink,3);
      l('M-6 -76 Q-49 -101 -76 -105 L-111 -128 M7 -65 Q44 -97 70 -105 L101 -127 M-26 -92 L-24 -136 M24 -83 L61 -142',ink,7);
      for(const [dx,dy,w] of [[-90,-116,39],[-52,-147,56],[66,-131,59],[11,-164,61],[4,-114,47]]){
        const h=blossom?w*.69:w*.29;
        e(dx,dy,w,h,blossom?'#bd5464':ink);
        rep(15,i=>{const a=i*tau/15;let ox=dx+w*.85*cos(a), oy=dy+h*.74*sin(a);e(ox,oy,w*r(.21,.33),h*r(.42,.7),blossom?pick(['#f59793','#ffd0ba','#e4767a']):pick([pine,'#314c35','#486339']))});
        rep(13,i=>{patch(dx+r(-w*.8,w*.65),dy+r(-h*.75,h*.42),r(.18,.61),blossom?ivory:'#7e8e48',r(-40,25))})
      }
      end();sprigs(214,blossom?lime:'#ebac43');
      if(blossom)rep(44,i=>e(r(12,340),r(98,230),r(1,3),r(.8,1.5),pink))
    }else if(v===3){
      daylight('#8acfc5',paper,1);water(128,sea);p('M0 211 Q68 153 193 194 T360 218V240H0Z',gold);
      g(x-8,y,1,0,pick([-1,1]));
      p('M-76 1 Q-58 -95 2 -144 L10 -140 Q-51 -66 -56 1Z','#9d5535',ink,2);
      rep(10,i=>{let a=i/10;line(-76+18*a+55*a*a,-2-139*a,-58+14*a+53*a*a,-1-137*a,ink,1.5)});
      rep(9,i=>{g(3,-142,r(.75,1.09),i*30-33,i<5?1:-1);
        if(i>=5){end();g(2,-143,r(.83,1.04),(i-5)*31-49,-1)}
        p('M0 0 Q53 -57 104 -6 Q85 -16 77 -11 L73 -20 71 -11 57 -13 53 -20 53 -11 33 -8 29 -15 27 -6Z',i%2?pine:leaf,ink,1.25);l('M5 -3Q41 -34 82 -18',lime,1);end()});
      rep(3,i=>o(i*14-12,-134+sin(i*3)*8,8,'#99522e',ink,1.8));end();
      sprigs(221,pine);rep(3,i=>bird(265+18*i,69-8*i,.72))
    }else{
      daylight('#ebc989',paper);hills(130,leaf,pine);water(147,sea);e(x,195,108,19,leaf);
      g(x,198);p('M-28 0 Q5 -21 -15 -96 L-59 -124 -45 -127 -4 -108 31 -144 36 -121 4 -82 Q1 -15 32 0Z','#684734',ink,3);
      e(0,-128,93,46,pine);
      rep(100,i=>{const a=i*tau/100,dx=94*cos(a),dy=-122+39*sin(a),L=r(55,117)-Math.max(0,54-Math.abs(dx));
        let c=pick([leaf,'#567e36',lime,'#97b64f',pine]);
        l('M'+F(dx)+' '+F(dy)+'q-15 -19 -29 -12 q11 -20 27 4 q-3 20 1 '+F(L),c,r(2,5));rep(4,j=>patch(dx+(j%2?3:-4),dy+L*j/4,.35,c,62+j%2*54))});
      end();sprigs(225,pine)
    }
  }else if(cat==='architecture'){
    daylight(pick(['#94c7c3','#fac28e','#b7d4d0']),paper,v%2);
    let x=r(139,214);
    if(v===0){
      water(127,sea);p('M0 171L49 125 103 145 149 129 199 169 249 168 283 188 360 205V240H0Z','#81503c');
      p('M0 172L52 126 105 136 161 134 238 178 155 166 104 153Z',leaf);
      g(x-5,157);q(-80,-30,57,30,paper);p('M-87 -30L-54 -50 -16 -30Z',terra,ink,2);q(-68,-24,12,14,sea);
      p('M-33 2L-19 -106H19L33 2Z',paper,ink,2);p('M-28 -34L-24 -66H24L28 -34Z',accent);
      q(-8,-24,16,26,ink,1);q(-8,-88,16,15,ink,5);q(-23,-129,46,26,ink,2);
      rep(3,i=>q(-17+i*13,-126,9,19,gold,1));p('M-29 -129L0 -146 29 -129Z',terra,ink,2);
      q(-30,-106,60,6,ink);line(-28,-115,28,-115,ink,2);rep(8,i=>line(-28+i*8,-115,-28+i*8,-103,ink,1.4));end();
      rep(22,i=>{let x=r(-20,320),y=r(183,244);p('M'+F(x)+' '+F(y)+' l29 -16 27 10 9 24 -66 3Z',pick([ink,'#573f36','#a36944']))});rep(4,i=>bird(262+i*21,70-10*i,.8))
    }else if(v===1){
      mountain(75,78,1.48,blue);hills(130,sea,pine);forest(188,.6,pine);g(x,217);
      q(-98,-6,196,14,paper);q(-108,5,216,16,red);
      rep(4,i=>{g(0,-i*40,.99-i*.094);
        q(-57,-42,114,41,accent);q(-50,-31,100,23,ink);rep(7,j=>q(-48+j*15,-31,7,27,paper));
        q(-74,-5,148,6,'#91372e');q(-72,-15,144,3,terra);rep(13,j=>q(-72+12*j,-15,3,12,terra));
        p('M-96 -49 Q-55 -33 0 -79 Q52 -36 96 -49 Q49 -15 -96 -49Z',ink);
        l('M-96 -49 Q-56 -24 0 -32 Q67 -27 96 -49',gold,2);end()});
      line(0,-174,0,-209,ink,3);rep(5,i=>e(0,-179-i*5,10-i,2,ink));o(0,-205,4,gold);end();
      fir(34,230,1.31,ink);fir(312,215,1.1,ink);sprigs(220,lime)
    }else if(v===2){
      hills(147,sea,leaf);g(x,209,.98);
      q(-145,-10,290,16,'#be8354');q(-136,-17,272,9,paper);q(-126,-24,252,8,'#cc965a');q(-108,-110,216,86,'#af714d');
      rep(7,i=>{let dx=-112+i*37.5;q(dx,-115,17,92,paper,3);q(dx+11,-112,5,87,'#edbf86');
        q(dx-5,-116,27,10,white,2);q(dx-4,-31,25,9,white,1);q(dx+4,-104,2,68,'#d39e63',1)});
      q(-133,-131,266,14,paper);p('M-138 -131 L0 -190 138 -131Z',paper,ink,2);p('M-108 -137L0 -180 108 -137Z','#b97044');
      o(0,-152,13,paper);rays(0,-152,11,paper,9);end();sprigs(215,pine)
    }else if(v===3){
      hills(161,leaf,lime);forest(172,.32,pine);rep(11,i=>p('M185 172L'+(i*52-125)+' 245 h32Z',pick([accent,gold,pink])));
      g(x,185);p('M-44 0L-22 -109H23L44 0Z',paper,ink,2);q(-10,-31,20,31,red,7);q(-43,-52,86,6,ink);rep(3,i=>q(-23+i*19,-42,9,8,sea));
      p('M-35 -104L0 -140 35 -104Z',accent,ink,2);
      g(0,-94,1,r(16,62));rep(4,i=>{g(0,0,1,90*i);q(-4,-89,8,89,ink);q(-3,-89,22,69,'#7c4d34',2);
        rep(6,j=>q(1,-85+11*j,15,8,white));end()});o(0,0,10,ink);o(0,0,6,gold);end();end();
    }else{
      hills(131,blue,sea);water(168,sea);
      g(x-180,0);rep(2,i=>{let u=79+i*201;q(u-10,40,21,144,red);q(u-8,41,10,139,accent);q(u-20,177,40,16,ink);q(u-14,34,28,10,accent)});
      l('M-45 129 Q40 106 79 40 Q178 202 280 40 Q325 111 421 132',red,5);
      rep(19,i=>{let u=79+i*201/18;line(u,40+324*(i/18)*(1-i/18),u,139,red,2)});
      q(-54,137,480,12,ink);q(-54,135,480,4,terra);end();rep(6,i=>bird(141+15*i,64-10*sin(i),r(.45,.9)))
    }
  }else if(cat==='scene'){
    if(v===0){
      daylight('#f6ad67',paper,1);
      rep(5,i=>{g(0,111+i*29);p('M-10 12 Q90 -51 171 -16 T371 0 V145H-10Z',[orange,'#e37837',gold,'#bc5130','#733928'][i]);
        l('M-10 16 Q90 -47 171 -12 T371 4',paper,1.2);end()});
      rep(4,i=>{g([77,298,166,340][i],[217,194,149,238][i],[1.14,.72,.34,.45][i],r(-5,5));
        l('M0 0V-108 M0 -35 Q-31 -35 -31 -54 V-74 M0 -57Q24 -57 24 -75V-88',pine,17);
        l('M-3 -1V-105 M-10 -38Q-34 -42 -34 -56 V-71',leaf,4);o(21,-99,6,accent);end()});sprigs(221,gold)
    }else if(v===1){
      daylight('#90c1d2',ivory);
      mountain(r(20,58),48,1.61,blue);mountain(280,31,1.81,sea);mountain(151,11,2.08,deep);
      hills(154,'#9ccfd6',paper);forest(167,.47,pine);
      p('M141 151Q240 164 192 180T275 203Q228 208 171 246H33Q69 211 190 205Q102 194 154 176Q195 160 141 151Z',sea);
      rep(24,i=>{const y=r(205,239);fir(i<12?r(-10,74):r(297,378),y,r(.27,1.14),pick([pine,ink,sea]))});
      fade(.75,()=>rep(38,i=>o(r(0,360),r(0,220),r(.5,1.65),white)))
    }else if(v===2){
      stars();const x=r(145,207);o(277,45,22,accent);
      rep(16,i=>o(x-14+i*3+r(-23,23),107-i*6,r(12,38),pick(['#845061','#a5584f','#59435a'])));
      rep(44,i=>{const a=r(0,PI),z=r(31,123);o(x+z*cos(a),94-z*sin(a),r(1,3),pick([orange,gold,accent]))});
      g(x,95);p('M-194 131L-71 46 -36 3 36 3 77 53 192 124V182H-194Z','#522f37');
      p('M-188 130L-61 53 -29 9 -90 121 -45 77 -77 142 8 63 43 145 62 84 146 140 88 77 173 127 V160H-188Z','#261f36');
      p('M-36 3Q-5 -12 36 3L59 31 26 19 50 60 15 28 3 42 -10 24 -45 51 -24 19 -71 51Z',terra);
      l('M-18 3L14 27 -6 58 30 81 11 112 80 160 M-14 10L-49 52 -89 71 -95 98 M33 7L58 44 89 66 93 88',orange,10);
      l('M-18 3L14 27 -6 58 30 81 11 112 80 160 M-14 10L-49 52 -89 71 -95 98',gold,3);
      e(0,4,36,6,gold);end();forest(245,.49,ink)
    }else if(v===3){
      stars();o(r(52,286),44,24,paper);
      rep(2,k=>rep(16,i=>{let x=i*25-2,y=F(r(73,150)+16*k);q(x,y,28,189-y,k?ink:blue);if(i%4===0)line(x+13,y,x+13,y-42,ink,2);
        rep(7,j=>rep(3,h=>{if(rng()>.55)q(x+4+h*7,y+7+j*12,4,6,pick([gold,pink,paper,orange]),.6)}))}));
      q(0,183,360,8,ink);water(190,deep);
      rep(8,i=>{let x=r(8,350),c=pick([pink,sky,orange,gold]);rep(7,j=>q(x+r(-11,9),194+6*j,r(4,17),r(.8,2),c))})
    }else{
      daylight('#afddc3');hills(91,leaf,pine);forest(90,.58,ink);
      let x=r(148,211);g(x,0);
      p('M-234 63L-93 80 -28 64 46 87 136 43 221 38 V215 H-234Z','#354f4b');
      rep(32,i=>{let u=pick([r(-210,-53),r(54,196)]),y=r(86,183);p('M'+F(u)+' '+F(y)+'l29 -8 14 36 -57 6Z',pick([leaf,sea,pine,ink]))});
      p('M-44 71L44 71 Q30 128 62 198 H-63 Q-25 117 -44 71Z','#b1e3d6');
      rep(13,i=>{let u=r(-32,31);l('M'+F(u)+' 74 q0 48 '+F(u*.36)+' '+F(r(54,124)),paper,r(1,6))});end();
      water(192,'#338785');rep(24,i=>e(x+r(-64,66),r(181,203),r(5,21),r(5,12),pick([white,sky,ivory])));
      rep(21,i=>{let u=pick([r(0,68),r(285,360)]);e(u,r(196,246),r(13,39),r(9,24),pick([pine,ink,leaf]))});sprigs(226,lime)
    }
  }else{
    if(v===0){
      daylight(pick(['#80bcc3','#87c8ce','#e4b786']),paper,1);
      mountain(79,113,1.41,blue);mountain(238,97,1.63,sea);hills(188,leaf,pine);
      rep(3,i=>cloud(75+i*93,-18+cycle(t+i/3)*292,.48+i*.19,ivory));
      rep(2,i=>{g((i?255:133)+sin(t*tau)*20,118+(0.5-cycle(t+.5+i*.5))*418,i?.6:1.04,4*sin(t*tau));
        l('M-20 20L-11 65 H11L20 20',ink,2.5);q(-15,61,30,21,'#875031',4);q(-16,59,32,5,gold);
        p('M-19 37 C-148 -107 148 -107 19 37 Z',i?blue:accent,ink,2);
        p('M-13 37 C-96 -107 96 -107 13 37Z',ivory);p('M-6 37 C-40 -107 40 -107 6 37Z',i?orange:accent);q(-19,32,38,7,ink,2);end()});
      forest(243,.34,ink)
    }else if(v===1){
      daylight('#f4bd81',paper,0);hills(148,blue,deep);water(153,sea);
      rep(4,i=>bird(280+i*17-25*sin(t*tau),58+4*sin(t*tau+i),.67));
      rep(2,i=>{g(-85+530*cycle(t+.5+i*.5),177+5*sin(2*t*tau+i)-i*19,i?.46:.94,4*sin(t*tau));
        p('M-75 -9H82 L61 15 -48 15Z',accent,ink,3);
        line(-8,-12,-8,-135,ink,4);p('M-10 -127L-70 -18H-10Z',white,ink,1.7);
        p('M-2 -121Q49 -77 70 -18H-2Z',gold,ink,1.7);p('M-2 -79Q25 -53 47 -18H-2Z',white);
        p('M-10 -135L-43 -123 -10 -116Z',accent);line(-64,0,70,0,ivory,3);
        rep(5,j=>o(-27+j*16,6,2,ink));end()});
      rep(13,i=>{let x=-48+cycle(i/13-t)*456;g(x,199+9*sin(i*2+t*tau));l('M-23 6Q-11 -3 0 5 T23 5',sky,3);end()})
    }else if(v===2){
      daylight(sky);mountain(112,34,1.53,blue);mountain(281,57,1.38,sea);hills(133,leaf,pine);
      q(0,185,360,55,'#ad7245');q(0,194,360,6,ink);rep(20,i=>q(i*20-4,200,8,12,'#73442d'));
      rep(2,i=>{g(-205+cycle(.5-t+i*.5)*692,180);
        g(101,0);q(0,-55,90,49,accent,4);q(-3,-60,96,8,ink,3);rep(4,j=>q(7+20*j,-44,14,18,paper,1));o(20,3,11,ink);o(70,3,11,ink);end()
        rep(8,j=>{let a=cycle(t*3+j/8);o(-59+a*132,-103-69*a+7*sin(t*tau),6+a*18,pick([ivory,white,'#ebdfbe']))});
        q(-87,-52,137,47,ink,15);q(-76,-96,24,55,ink);q(-82,-99,36,11,red,2);q(-7,-71,20,31,ink,8);
        q(22,-85,63,73,accent,3);q(17,-92,74,10,ink,3);q(34,-74,36,28,white,3);q(49,-73,5,27,ink);
        q(-94,-19,181,13,terra,3);q(-79,-41,9,15,gold);
        rep(3,j=>{g(-54+j*50,-4,1,-t*1080);o(0,0,18,ink);o(0,0,13,accent);rep(3,k=>{g(0,0,1,60*k);line(-12,0,12,0,paper,2);end()});o(0,0,4,ink);end()});end()});
      sprigs(234,pine)
    }else if(v===3){
      stars();o(270,49,23,white);o(277,41,20,deep);
      rep(6,i=>{const a=cycle(t+i/6);g(400-a*547+r(-42,50),-54+a*325+r(-40,33),r(.56,1.32),-31);
        p('M0 -6 L136 0 0 6Z',orange);p('M0 -4 L92 0 0 4Z',paper);o(0,0,6,ivory);end()});
      mountain(71,91,1.51,blue);mountain(279,108,1.28,sea);hills(181,pine,ink);forest(216,.58,ink)
    }else{
      daylight('#f8b080',white);hills(167,sea,pine);q(0,212,360,28,'#c38844');
      g(r(153,205),112);p('M-57 106L0 -4 57 106H44L0 18 -44 106Z',ink);q(-66,104,132,8,red);
      o(0,0,83,'none',ink,4);o(0,0,70,'none',white,2);
      rep(10,i=>{const a=360*t+36*i;g(0,0,1,a);line(0,0,83,0,ink,2);line(0,0,70,22,ink,1);
        g(83,0,1,-a);q(-12,-4,24,21,[accent,gold,blue,leaf,pink,red,lime,orange,sea,blue][i],4);q(-10,-2,20,9,white,1);q(-13,-6,26,4,ink,2);end();end()});
      o(0,0,12,gold,ink,3);o(0,0,6,accent);end();
      rep(2,i=>{g(i?306:35,221,.82);q(-33,-38,68,38,white);p('M-45 -37L0 -79 45 -37Z',accent);p('M-12 -37L0 -79 13 -37Z',white);q(-12,-30,24,30,ink);end()})
    }
  }
  // Delicate paper flecks. Kept fixed across the frames of a given clip.
  fade(.13,()=>{let specks='';rep(156,i=>{specks+='M'+F(r(0,360))+' '+F(r(0,240))+'h'+F(r(.4,1.4))});l(specks,ink,.7)});
  return '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="240" viewBox="0 0 360 240" stroke-linejoin="round" stroke-linecap="round">'+b+'</svg>';
}
