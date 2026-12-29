// Seven Straight (/seven-straight): one game, a version per category. The page alone is the list of versions; #football, #basketball ... play one.
// Rounds come from data/seven/<category>.json (scripts/seven/build.py). Percentages need drive_answers.sql in Supabase; without it they stay hidden.
{
const $=id=>document.getElementById(id), SECS=25, ORD=['1st','2nd','3rd','4th'], T=260;
const rep=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('');
const rect=(x,y,w,h,f,o='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${o}/>`;
const text=(x,y,t,size,fill='#fff',o='')=>`<text x="${x}" y="${y}" text-anchor="middle" font-family="var(--disp),Impact,sans-serif" font-weight="800" font-size="${size}" fill="${fill}" ${o}>${t}</text>`;
// a player from above, shoulders facing dir (1 = right, -1 = left)
const man=(x,y,c,h,dir)=>`<g transform="translate(${x} ${y})"><ellipse cx="3" cy="4" rx="7" ry="12" fill="#0003"/><ellipse rx="7" ry="12" fill="${c}"/><circle cx="${dir*2}" r="6.5" fill="${h}"/></g>`;
const guards=(list,c,h)=>list.map(([x,y])=>man(x,y,c,h,-1)).join('');

// ---------- the versions ----------
// pos: where the marker stands before question 1 and after each right answer. at: what the scoreboard says there. art: the scene. ball: the marker.
const V={
football:{name:'Touchdown Drive',tab:'Football',bg:'#0d2414',acc:'#ff6a13',on:'#1a0d00',disp:"'Saira Condensed'",noun:'player',
  tag:'Down 3 in the 4th quarter. Go 90 yards.',story:'4th quarter, down by 3. Drive the field and score.',move:'Every right answer moves the ball. Get all seven and it’s a touchdown.',
  go:'Hike it',round:'Drive',unit:'play',atl:'Ball on',at:['Own 10','Own 25','Own 43','Opp 45','Opp 28','Opp 14','Opp 3','End zone'],pos:[10,25,43,55,72,86,97,105].map(y=>[100+y*10,130]),
  win:'Touchdown!',won:'You were down by 3 in the 4th quarter, drove the field and won it.',lose:'You lose by 3.',last:'goal to go',bad:'Incomplete.',out:'Turnover on downs',stuffed:'Stuffed at the goal line',end:'🏈',downs:true,
  gain:['15 yards','18 yards','12 yards','17 yards','14 yards','11 yards','3 yards'],
  art(){const X=y=>100+y*10;let s=rep(10,i=>rect(100+i*100,0,100,T,i%2?'#37893f':'#2f7d3b'))+rect(0,0,100,T,'#1d3f8a')+rect(1100,0,100,T,'#c8202f');
    s+=`<g transform="translate(64 130) rotate(-90)">${text(0,0,'DEFENSE',44)}</g><g transform="translate(1136 130) rotate(90)">${text(0,0,'TOUCHDOWN',44)}</g><g stroke="#fff" stroke-width="2">`;
    for(let y=0;y<=100;y+=5)s+=`<path d="M${X(y)} 0V260" ${y%100?'opacity=".75"':'stroke-width="5"'}/>`;
    for(let y=1;y<100;y++)if(y%5)s+=`<path d="M${X(y)} 4v8M${X(y)} 248v8M${X(y)} 92v7M${X(y)} 161v7" opacity=".6" stroke-width="1.5"/>`;
    s+='</g>';for(let y=10;y<100;y+=10){const n=''+(y>50?100-y:y);s+=text(X(y)-13,246,n[0],28)+text(X(y)+13,246,0,28)}
    return s+'<path class="mv follow" d="M0 0V260" stroke="#ffd23f" stroke-width="3"/>'},
  crew(){return[96,113,130,147,164,30,222].map(y=>man(-14,y,'#c8202f','#8f1420',1)).join('')+man(-42,130,'#c8202f','#8f1420',1)+man(-62,150,'#c8202f','#8f1420',1)+guards([[14,104],[14,122],[14,139],[14,157],[42,100],[42,160],[36,34],[36,220],[82,130]],'#1d3f8a','#102a63')},
  ball:'<ellipse rx="10" ry="6" fill="#7a3f1c" stroke="#fff" stroke-width="1.5"/><path d="M-4 0h8M-2 -2v4M1 -2v4" stroke="#fff" stroke-width="1.2"/>'},

basketball:{name:'Buzzer Beater',tab:'Basketball',bg:'#2a1a0e',acc:'#ff7a1a',on:'#1a0d00',disp:'Bungee',noun:'player',
  tag:'Down 1, last possession. Get to the rim.',story:'Down by 1, last possession. Get it to the rim before the buzzer.',move:'Every right answer moves the ball up the floor. The seventh is the shot.',
  go:'Inbound it',round:'Possession',unit:'question',atl:'Ball at',at:['Baseline','Backcourt','Backcourt','Midcourt','The key','The wing','The paint','The rim'],pos:[[60,130],[220,190],[400,90],[600,130],[790,170],[900,60],[1030,150],[1112,130]],
  win:'It’s good at the buzzer!',won:'You were down by 1 with one possession left, and you beat the buzzer.',lose:'You lose by 1.',last:'the shot',bad:'Off the rim.',out:'Turnover',stuffed:'Blocked at the rim',end:'🏀',
  art(){let s=rect(0,0,1200,T,'#c98d4f')+rep(13,i=>rect(0,i*20+18,1200,1.5,'#b67a3e'))+rep(24,i=>rect(i*50+(i%2?20:0),(i*60)%240+18,1.5,20,'#b67a3e'));
    s+=rect(0,82,150,96,'#7a2614')+rect(1050,82,150,96,'#7a2614')+'<g fill="none" stroke="#fff" stroke-width="4">'+'<rect x="20" y="8" width="1160" height="244"/><path d="M600 8V252"/><circle cx="600" cy="130" r="46"/>'+[[20,1],[1180,-1]].map(([x,d])=>`<path d="M${x} 82h${130*d}v96h${-130*d}M${x+130*d} 100a30 30 0 0 ${d>0?1:0} 0 60M${x} 24h${90*d}Q${x+300*d} 130 ${x+90*d} 236h${-90*d}"/>`).join('')+'</g>';
    return s+[[72,1],[1128,-1]].map(([x,d])=>`<path d="M${x-16*d} 104V156" stroke="#fff" stroke-width="6"/><circle cx="${x}" cy="130" r="13" fill="#7a2614" stroke="#ff7a1a" stroke-width="5"/>`).join('')+guards([[470,150],[700,60],[720,200],[930,190],[985,100]],'#23408f','#5a3a24')},
  ball:'<circle r="11" fill="#e8701a" stroke="#3a1a08" stroke-width="2"/><path d="M-11 0H11M0-11V11M-7-8Q0 0-7 8M7-8Q0 0 7 8" stroke="#3a1a08" stroke-width="1.5" fill="none"/>'},

baseball:{name:'Walk-Off',tab:'Baseball',bg:'#0f2a17',acc:'#e2231a',on:'#fff',disp:"'Roboto Slab'",noun:'player',
  tag:'Tied in the 9th. Race all the way around.',story:'Bottom of the 9th, tied, and your ball just rolled to the wall. Get all the way home.',move:'Every right answer gets you halfway to the next base. The seventh brings you home.',
  go:'Batter up',round:'At-bat',unit:'question',atl:'Runner',at:['At the plate','To 1st','1st base','To 2nd','2nd base','To 3rd','3rd base','Home'],pos:[[600,226],[712,184],[824,142],[712,96],[600,52],[488,96],[376,142],[600,226]],wrapX:true,
  win:'Walk-off home run!',won:'It was tied in the 9th, and you ran all the way around for an inside-the-park walk-off.',lose:'You’re out, and you lose in extra innings.',last:'heading home',bad:'Close play.',out:'You’re out',stuffed:'Tagged out at the plate',end:'⚾',
  art(){let s=rect(0,0,1200,T,'#2f7d3b')+rep(12,i=>rect(i*100,0,50,T,'#37893f'))+'<path d="M0 0H1200V26Q600-20 0 26Z" fill="#12351f"/>';
    s+='<path d="M600 250L300 142Q600-30 900 142Z" fill="#b5733f"/><path d="M600 210L440 142L600 74L760 142Z" fill="#37893f"/><path d="M600 236L20 28M600 236L1180 28" stroke="#fff" stroke-width="4"/><ellipse cx="600" cy="142" rx="30" ry="13" fill="#b5733f"/><rect x="592" y="139" width="16" height="4" fill="#fff"/><ellipse cx="600" cy="230" rx="48" ry="20" fill="#b5733f"/>';
    s+=[[824,142],[600,52],[376,142]].map(([x,y])=>`<path d="M${x-14} ${y}l14-8 14 8-14 8z" fill="#fff"/>`).join('')+'<path d="M590 222h20v8l-10 7-10-7z" fill="#fff"/>';
    return s+guards([[600,132],[850,120],[690,62],[505,66],[345,120],[600,22],[240,40],[960,40]],'#23408f','#12235a')},
  ball:'<g><ellipse cy="3" rx="10" ry="15" fill="#0004"/><ellipse rx="9" ry="14" fill="#e2231a" stroke="#fff" stroke-width="2"/><circle cy="-3" r="7" fill="#8f1420" stroke="#fff" stroke-width="1.5"/></g>'},

hockey:{name:'Overtime Winner',tab:'Hockey',bg:'#0f1f2e',acc:'#d2232a',on:'#fff',disp:"'Barlow Condensed'",noun:'player',
  tag:'Sudden death. Take it end to end.',story:'Overtime. Next goal wins. Take the puck end to end.',move:'Every right answer moves the puck up the ice. The seventh is the goal.',
  go:'Drop the puck',round:'Rush',unit:'question',atl:'Puck in',at:['Own end','Own circle','Own blue line','Center ice','Their blue line','The circle','The slot','The net'],pos:[[110,130],[230,190],[400,80],[600,130],[790,180],[930,70],[1030,140],[1124,130]],
  win:'You win it in overtime!',won:'Sudden death, end to end, and you scored the winner.',lose:'They score the other way, and you lose in overtime.',last:'the shot',bad:'Blocked.',out:'Turnover',stuffed:'Robbed by the goalie',end:'🏒',
  art(){let s=rect(0,0,1200,T,'#0f1f2e')+'<rect x="14" y="8" width="1172" height="244" rx="70" fill="#eef5fa"/>'+rect(400,8,12,244,'#2458b8')+rect(788,8,12,244,'#2458b8')+rect(596,8,8,244,'#d2232a')+rect(94,14,4,232,'#d2232a')+rect(1102,14,4,232,'#d2232a');
    s+='<g fill="none" stroke="#d2232a" stroke-width="3"><circle cx="600" cy="130" r="44" stroke="#2458b8"/>'+[230,970].map(x=>[68,192].map(y=>`<circle cx="${x}" cy="${y}" r="36"/>`).join('')).join('')+'</g>'+[230,970].map(x=>[68,192].map(y=>`<circle cx="${x}" cy="${y}" r="5" fill="#d2232a"/>`).join('')).join('');
    s+='<path d="M98 104a34 28 0 0 1 0 52zM1102 104a34 28 0 0 0 0 52z" fill="#a9d3ee"/>'+'<path d="M96 112H76v36h20M1104 112h32v36h-32" fill="#fff" stroke="#d2232a" stroke-width="4"/>';
    return s+guards([[500,160],[690,70],[860,130],[1000,200],[1092,130]],'#16324a','#0b1a27')},
  ball:'<ellipse cy="2" rx="12" ry="8" fill="#0004"/><ellipse rx="11" ry="7" fill="#111" stroke="#666" stroke-width="1.5"/>'},

soccer:{name:'Stoppage Time',tab:'Soccer',bg:'#0b1030',acc:'#2ff3a0',on:'#06231a',disp:'Anton',noun:'player',
  tag:'Level at 90+4. One last attack.',story:'90+4 minutes, still level. One last attack to win it.',move:'Every right answer moves the ball up the pitch. The seventh is the finish.',
  go:'Kick it off',round:'Attack',unit:'question',atl:'Ball in',at:['Own box','Own half','Own half','Center circle','Final third','The wing','The box','The net'],pos:[[120,130],[270,190],[430,80],[600,130],[770,180],[920,50],[1050,140],[1166,130]],
  win:'Goal! You win it at the death!',won:'It was level in stoppage time, and your last attack won it.',lose:'They break away and you lose it at the death.',last:'the finish',bad:'Cut out.',out:'You lost the ball',stuffed:'Saved on the line',end:'⚽',
  art(){let s=rep(12,i=>rect(i*100,0,100,T,i%2?'#2f8a45':'#277a3b'))+'<g fill="none" stroke="#fff" stroke-width="3"><rect x="40" y="10" width="1120" height="240"/><path d="M600 10V250M40 60h150v140H40M1160 60h-150v140h150M40 98h58v64H40M1160 98h-58v64h58M190 100q34 30 0 60M1010 100q-34 30 0 60"/><circle cx="600" cy="130" r="50"/></g>';
    s+='<path d="M40 106H18v48h22M1160 106h22v48h-22" fill="#ffffff55" stroke="#fff" stroke-width="4"/>';
    return s+guards([[500,170],[690,70],[840,120],[900,210],[985,70],[1000,180],[1140,130]],'#c8202f','#5a1018')},
  ball:'<circle r="10" fill="#fff" stroke="#111" stroke-width="1.5"/><path d="M0-4l4 3-1.5 5h-5L-4-1zM0-10v6M9-3L4-1M6 8L2.5 4M-6 8l3.5-4M-9-3l5 2" fill="#111" stroke="#111" stroke-width="1"/>'},

golf:{name:'Final Hole',tab:'Golf',bg:'#0a2e21',acc:'#f2c230',on:'#1d1600',disp:"'Playfair Display'",noun:'golfer',
  tag:'One hole left, tied for the lead.',story:'Last hole of the tournament, tied for the lead. Get it in the cup.',move:'Every right answer moves the ball toward the hole. The seventh is the winning putt.',
  go:'Tee it up',round:'Hole',unit:'question',atl:'To the pin',at:['540 yards','410 yards','300 yards','190 yards','90 yards','30 yards','8 feet','In the cup'],pos:[[80,150],[290,120],[470,140],[660,170],[860,140],[990,120],[1062,134],[1090,128]],
  win:'It drops! You win!',won:'You were tied on the last hole and made the winning putt.',lose:'You lose by a stroke.',last:'the winning putt',bad:'In the rough.',out:'You lose the hole',stuffed:'It lips out',end:'⛳',
  art(){let s=rect(0,0,1200,T,'#1d5a35')+rep(46,i=>{const x=(i*83)%1200,y=i%2?18+(i*7)%22:236-(i*5)%18;return`<circle cx="${x}" cy="${y}" r="${15+i%4*3}" fill="${i%3?'#144426':'#0f3a20'}"/>`});
    s+='<path d="M40 150Q200 70 420 120T760 150T1000 110Q1160 70 1160 130T1000 175T740 205T400 190T40 170Z" fill="#4c9a4f"/><path d="M560 60q70-22 130 8t80 22-60 22-110-16-40-36z" fill="#3c8fc4"/><ellipse cx="1080" cy="130" rx="84" ry="48" fill="#79c267"/><ellipse cx="960" cy="180" rx="38" ry="15" fill="#ead9a4"/><ellipse cx="1010" cy="72" rx="30" ry="12" fill="#ead9a4"/><rect x="56" y="134" width="44" height="32" rx="4" fill="#79c267"/>';
    return s+'<ellipse cx="1090" cy="131" rx="8" ry="4" fill="#0c2a16"/><path d="M1090 130V62" stroke="#fff" stroke-width="3"/><path d="M1091 62l34 12-34 12z" fill="#e2231a"/>'},
  ball:'<ellipse cy="5" rx="8" ry="4" fill="#0004"/><circle r="8" fill="#fff" stroke="#9aa79e" stroke-width="1.5"/>'},

heroes:{name:'Save the City',tab:'Superheroes',bg:'#100c2e',acc:'#ffcc00',on:'#1d1600',disp:'Bangers',noun:'character',
  tag:'A bomb is ticking across town.',story:'There’s a bomb on the tallest tower in town. Cross the city and stop it.',move:'Every right answer gets you a few rooftops closer. The seventh stops the bomb.',
  go:'Take off',round:'Mission',unit:'question',atl:'You’re over',at:['Home base','The docks','Old town','The bridge','Midtown','The bank','The tower','The bomb'],pos:[[70,150],[230,110],[390,130],[560,90],[730,120],[890,80],[1030,96],[1128,52]],
  win:'You saved the city!',won:'You crossed the city and stopped the bomb with seconds to spare.',lose:'The bomb goes off.',last:'the bomb',bad:'Knocked back.',out:'The villain wins',stuffed:'Wrong wire',end:'💥',
  art(){let s=rect(0,0,1200,T,'#1b1550')+'<circle cx="980" cy="52" r="0"/><circle cx="330" cy="48" r="26" fill="#fff4c2"/>'+rep(40,i=>`<circle cx="${(i*137)%1200}" cy="${(i*53)%110}" r="${1+i%3*.5}" fill="#fff" opacity=".7"/>`);
    s+=rep(16,i=>rect(i*78-10,120+(i*37)%46,66,150,'#2a2170'));
    s+=rep(14,i=>{const x=i*88,h=70+(i*41)%62,y=T-h;return i>11?'':rect(x,y,74,h,'#0b0824')+rep(8,k=>(i+k)%3?rect(x+10+(k%4)*15,y+12+(k>3?22:0),8,11,'#ffcc00','opacity=".8"'):'')});
    return s+rect(1084,70,88,190,'#0b0824')+rep(15,k=>rect(1096+(k%3)*24,92+(k/3|0)*30,13,15,k%4?'#ffcc00':'#3a2f86','opacity=".8"'))+'<circle cx="1128" cy="54" r="15" fill="#e2231a" stroke="#fff" stroke-width="3"/><path d="M1138 42q8-14 18-8" stroke="#fff" stroke-width="3" fill="none"/><circle cx="1158" cy="34" r="5" fill="#ffcc00"/>'},
  ball:'<path d="M-6-4L-38-14Q-30 2-36 14L-6 6z" fill="#e2231a"/><rect x="-12" y="-6" width="30" height="12" rx="6" fill="#2ea0ff"/><circle cx="22" r="8" fill="#f2c39b"/><path d="M28 0h16" stroke="#2ea0ff" stroke-width="6" stroke-linecap="round"/>'},

movies:{name:'Red Carpet',tab:'Movies',bg:'#140606',acc:'#e50914',on:'#fff',disp:'Limelight',noun:'movie',that:true,
  tag:'Walk the carpet and take the trophy.',story:'It’s awards night. Walk the red carpet and take the trophy.',move:'Every right answer gets you further down the carpet. The seventh gets you the trophy.',
  go:'Step out',round:'Premiere',unit:'question',atl:'You’re at',at:['The limo','The cameras','The fans','The press','The doors','The aisle','The stage','The trophy'],pos:[[170,176],[300,176],[440,176],[590,176],[740,176],[880,176],[1020,150],[1104,140]],
  win:'And the winner is you!',won:'You walked the whole carpet and took home the trophy.',lose:'Somebody else takes the trophy.',last:'the trophy',bad:'Awkward pause.',out:'You leave empty-handed',stuffed:'They read the wrong name',end:'🏆',
  art(){let s=rect(0,0,1200,T,'#1f0a0e')+rep(6,i=>`<path d="M${120+i*150} 0l-60 160h120z" fill="#fff" opacity=".05"/>`)+rect(0,150,1200,110,'#120507')+'<path d="M120 200H1200V160H150z" fill="#c4101b"/>';
    s+=rep(38,i=>{const x=190+i*20;return`<circle cx="${x}" cy="${116+i%3*6}" r="8" fill="${['#5b3b3f','#7a5a4c','#463035'][i%3]}"/>`+rect(x-10,124+i%3*6,20,34,['#2c1a1f','#3a2329','#241318'][i%3])+(i%5===1?`<path d="M${x} 92l3 9 9 3-9 3-3 9-3-9-9-3 9-3z" fill="#fff"/>`:'')});
    s+=rep(10,i=>rect(180+i*84,208,5,34,'#f2c230')+(i<9?`<path d="M${182+i*84} 214q42 22 84 0" stroke="#e50914" stroke-width="5" fill="none"/>`:''));
    s+='<path d="M20 200q0-26 26-28l14-22h50l16 22q18 2 18 28z" fill="#000" stroke="#555" stroke-width="2"/><circle cx="50" cy="202" r="11" fill="#333"/><circle cx="116" cy="202" r="11" fill="#333"/>';
    return s+rect(970,0,230,T,'#4a0b12')+rep(8,i=>rect(970+i*30,0,14,150,'#6b111b'))+'<path d="M970 176l30-20H1200V260H970z" fill="#8a5a2c"/>'+rect(1086,146,36,14,'#f2c230')+'<path d="M1104 90a8 8 0 1 1 .1 0M1094 108h20l-5 38h-10z" fill="#f2c230"/>'},
  ball:'<ellipse cy="28" rx="16" ry="5" fill="#0006"/><path d="M-11-2h22l-4 30H-7z" fill="#111" stroke="#fff" stroke-width="1.5"/><path d="M-4-2h8l-4 9z" fill="#fff"/><circle cy="-11" r="8.5" fill="#f2c39b" stroke="#fff" stroke-width="1.5"/>'},

music:{name:'Number One Hit',tab:'Music',bg:'#0e0e20',acc:'#1ed760',on:'#06230f',disp:'Righteous',noun:'artist',
  tag:'Your song just charted at No. 100.',story:'Your song just hit the chart at No. 100. Take it to No. 1.',move:'Every right answer moves your song up the chart. The seventh takes it to No. 1.',
  go:'Press play',round:'Track',unit:'question',atl:'On the chart',at:['No. 100','No. 75','No. 50','No. 30','No. 15','No. 5','No. 2','No. 1'],pos:[218,200,180,158,134,108,82,52].map((y,i)=>[96+i*144,y-15]),
  win:'You’re No. 1!',won:'Your song went all the way from No. 100 to No. 1.',lose:'Your song drops off the chart.',last:'the top spot',bad:'Off key.',out:'Off the chart',stuffed:'Stuck at No. 2',end:'🎵',
  art(){const H=[218,200,180,158,134,108,82,52],N=[100,75,50,30,15,5,2,1];let s=rect(0,0,1200,T,'#17173a')+rep(60,i=>{const h=20+((i*47)%90);return rect(i*20+4,T-h-20,11,h+20,'#23235a')});
    return s+H.map((y,i)=>rect(32+i*144,y,128,T-y,i===7?'#1ed760':['#5a35d6','#6a3bdc','#7b41e0','#9446dc','#b04bd0','#cc4fb8','#e2559a'][i])+text(96+i*144,Math.min(y+34,252),N[i],28,i===7?'#06230f':'#fff')).join('')+'<path d="M1076 26l10 8 12-14 12 14 10-8-4 0z" fill="none"/>'},
  ball:'<circle r="15" fill="#111" stroke="#fff" stroke-width="2"/><circle r="9" fill="none" stroke="#555"/><circle r="5" fill="#1ed760"/><circle r="1.5" fill="#111"/>'},

geo:{name:'Around the World',tab:'Geography',bg:'#08203a',acc:'#ffb703',on:'#1d1300',disp:"'Lilita One'",noun:'country',nouns:'countries',that:true,
  tag:'One plane. Seven stops to get home.',story:'You bet you could fly all the way around the world. Seven stops and you’re home.',move:'Every right answer flies you to the next stop. The seventh gets you home.',
  go:'Take off',round:'Flight',unit:'question',atl:'You’re over',at:['New York','London','Paris','Cairo','Delhi','Tokyo','Sydney','Home'],pos:[[80,120],[232,84],[384,66],[536,96],[688,70],[840,88],[980,72],[1118,150]],
  win:'You made it around the world!',won:'You flew all the way around the world and won the bet.',lose:'You lose the bet.',last:'heading home',bad:'Turbulence.',out:'Grounded',stuffed:'Stuck at the last gate',end:'🌍',
  art(){let s=rect(0,0,1200,T,'#79c4ea')+rep(9,i=>{const x=60+i*142,y=26+(i*37)%54;return`<path d="M${x} ${y}q4-14 20-12 10-14 26-4 18-2 18 16z" fill="#fff" opacity=".85"/>`})+rect(0,206,1200,54,'#2b7fb8')+'<path d="M0 206q150-20 560 0H0zM470 206q200-26 420 0zM860 206q180-22 340 0z" fill="#5fae5b"/>'+rect(0,204,1200,8,'#5fae5b');
    s+=[[20,96],[44,66],[72,112],[98,82]].map(([x,h],i)=>rect(x,206-h,22,h,['#51627a','#3f4f66'][i%2])).join('')+'<path d="M55 140l0-26" stroke="#3f4f66" stroke-width="4"/>';
    s+=rect(218,112,28,94,'#b98a4a')+'<path d="M214 112h36l-18-30z" fill="#7a5a2c"/><circle cx="232" cy="130" r="10" fill="#fff" stroke="#3a2a12" stroke-width="2"/><path d="M232 130v-7M232 130h5" stroke="#3a2a12" stroke-width="2"/>';
    s+='<path d="M384 78l7 60 22 68h-15q-14-26-28 0h-15l22-68z" fill="#6b5344"/><path d="M370 140h28M364 164h40" stroke="#c9b09c" stroke-width="4"/>';
    s+='<path d="M470 206l56-76 56 76z" fill="#dcb364"/><path d="M526 130l56 76h-30z" fill="#b98f45"/><path d="M556 206l36-48 36 48z" fill="#e6c27c"/>';
    s+='<path d="M640 206v-44h96v44z" fill="#f6f1e6"/><path d="M660 164q-4-36 28-50 32 14 28 50z" fill="#fff"/><path d="M688 114v-14" stroke="#c9a94c" stroke-width="3"/><path d="M678 206v-22q10-14 20 0v22z" fill="#8aa0b4"/>'+[632,738].map(x=>rect(x,130,7,76,'#f6f1e6')).join('');
    s+=[0,1,2].map(i=>`<path d="M${800+i*7} ${182-i*26}h${80-i*14}l-10-13h${-60+i*14}z" fill="#c4242e"/>`+rect(816+i*4,182-i*26,48-i*8,14,'#f6e7d2')).join('')+rect(816,196,48,10,'#f6e7d2');
    s+='<path d="M926 206q4-52 40-58-10 28-4 58zM958 206q6-60 44-64-12 34-6 64zM992 206q8-44 40-50-10 26-6 50z" fill="#fff" stroke="#b9c7d2" stroke-width="2"/>'+rect(918,200,122,8,'#c9b09c');
    return s+'<path d="M1074 170l44-34 44 34z" fill="#c4242e"/>'+rect(1084,170,68,36,'#fff2d6')+rect(1110,180,16,26,'#7a4a24')+'<path d="M80 120Q160 70 232 84T384 66 536 96 688 70 840 88 980 72 1118 150" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="4 10"/>'},
  ball:'<path d="M-24-2L-32-14h7l11 11zM-26 0Q0-9 24-3q8 3 0 6Q0 8-26 5z" fill="#fff" stroke="#24405c" stroke-width="1.5"/><path d="M4 0L-12 16h8L14 2z" fill="#ffb703" stroke="#24405c" stroke-width="1.5"/>'},

animals:{name:'Great Migration',tab:'Animals',bg:'#0f2a1a',acc:'#f4a261',on:'#2a1303',disp:"'Luckiest Guy'",noun:'animal',that:true,
  tag:'Lead the herd across to water.',story:'The dry season is here. Lead your herd across the plains to water.',move:'Every right answer moves the herd along. The seventh gets them to the water.',
  go:'Move out',round:'Trek',unit:'question',atl:'The herd is at',at:['Dry plains','Thorn trees','Rocky hill','Lion country','Tall grass','The river','Last ridge','The water'],pos:[[70,180],[210,170],[370,186],[530,172],[690,184],[830,172],[960,182],[1070,186]],
  win:'The herd made it!',won:'You led the herd the whole way, and they made it to the water.',lose:'The herd turns back.',last:'the water',bad:'Wrong turn.',out:'The herd is lost',stuffed:'So close to the water',end:'🐾',
  art(){let s=rect(0,0,1200,T,'#f7c27a')+'<circle cx="640" cy="66" r="34" fill="#fff0c4"/><path d="M0 118l130-34 120 30 170-50 150 50 190-30 170 34 270-40V260H0z" fill="#c98a4b"/><path d="M0 142q300-22 600 0t600-6V260H0z" fill="#d9a55c"/><path d="M640 150q300-26 560-10V260H760Q700 210 640 150z" fill="#7fa850"/>';
    s+=[[150,132,1],[262,120,.8],[620,124,.9],[900,126,1.1],[1010,118,.8]].map(([x,y,k])=>`<g transform="translate(${x} ${y}) scale(${k})"><path d="M-3 30L0-6l3 36zM0 0l-20-16M0-2l22-16" stroke="#5a3a1c" stroke-width="4" fill="#5a3a1c"/><path d="M-46-14q46-34 92 0-46-10-92 0z" fill="#4d7a35"/></g>`).join('');
    s+='<path d="M430 160l26-36 34-10 22 20 26 26z" fill="#8a6a4a"/><path d="M806 146q-20 30 6 56t10 58h60q0-34-24-60t-6-54z" fill="#5aa9d6"/>'+rep(26,i=>`<path d="M${20+i*30} ${224+i%4*8}l4-14 4 14 5-10-3 12z" fill="#a87a35"/>`);
    return s+'<ellipse cx="1130" cy="222" rx="96" ry="34" fill="#4a9fd0"/><ellipse cx="1130" cy="216" rx="70" ry="18" fill="#7fc4e8"/>'},
  ball:[[-34,8,.75],[-20,-8,.75],[0,0,1]].map(([x,y,k])=>`<g transform="translate(${x} ${y}) scale(${k})"><path d="M-14-6Q0-16 14-9l8-4 8 6-7 7-5 5v14h-4V6H-8v13h-4V4z" fill="#4a3a33" stroke="#fff" stroke-width="1.2"/><path d="M20-13q-3-7 4-8M25-12q4-6 0-10" stroke="#fff" stroke-width="2" fill="none"/></g>`).join('')}
};

// ---------- state ----------
let v=null,k='',P=[],DR=[],KEY=[],ALT=[],SAME=new Map(),g=null,sel=0,hits=[],tick=0,shown=0,cur=0,done={},ct=0;
const cache={};
const get=(n,d)=>{try{return JSON.parse(localStorage.getItem(n))??d}catch(e){return d}},put=(n,x)=>{try{localStorage.setItem(n,JSON.stringify(x))}catch(e){}};
const save=()=>{put('s7:'+k,{done,cur})};
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[.'’"]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
const cap=s=>s[0].toUpperCase()+s.slice(1);
const theme=(e,x)=>{for(const n of['bg','acc','on','disp'])e.style.setProperty('--'+n,x[n])};

function hub(){
  clearInterval(tick);g=null;v=null;document.body.removeAttribute('style');$('game').hidden=true;$('hub').hidden=false;$('toall').hidden=$('tocat').hidden=true;document.title='Seven Straight – Answer Seven in a Row to Win | Hall of Chain';
  $('tiles').replaceChildren(...Object.entries(V).map(([id,x])=>{const a=document.createElement('a'),d=Object.values(get('s7:'+id,{}).done||{}).filter(n=>n===7).length;a.className='tile';a.href='#'+id;theme(a,x);
    const mx=x.wrapX?600:x.pos[7][0]-150,b=x.pos[5];a.innerHTML=`<svg viewBox="${Math.min(Math.max(mx-290,0),620)} 10 580 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${x.art().replace(/<path class="mv follow"[^>]*>/,'')}<g transform="translate(${b[0]} ${b[1]})">${x.ball}</g></svg><div><em>${x.tab}</em><b>${x.name}</b><span>${x.tag}</span>${d?`<span>${d} won so far</span>`:''}</div>`;return a}));
}

async function open(id){
  clearInterval(tick);g=null;k=id;v=V[id];theme(document.body,v);$('hub').hidden=true;$('game').hidden=false;$('toall').hidden=$('tocat').hidden=false;$('tocat').href='/#'+id;$('tocat').textContent=v.tab;
  document.title=`${v.name} – ${v.tab} Trivia, Seven Straight | Hall of Chain`;
  $('name').textContent=v.name;$('spotl').textContent=v.atl;$('downl').textContent=v.downs?'Down':'Misses left';$('story').textContent=v.story;$('field').setAttribute('aria-label',v.name+': the picture shows how far you have come');
  $('rules').innerHTML=[v.move,`Each question fits fewer ${v.nouns||v.noun+'s'} than the last. The final one has only one or two right answers.`,`<b>You can’t use the same ${v.noun} twice</b>, so think about who you’ll need at the end.`.replace('who you',v.that?'which ones you':'who you'),
    v.downs?'A wrong name or a run-out clock costs a down. Four on one play and you turn it over. A right answer resets you to 1st down.':'A wrong answer or a run-out clock is a miss. Four misses on one question and it’s over. A right answer gives you all four back.'].map(t=>`<li>${t}</li>`).join('');
  $('ans').placeholder=`Name ${/^[aeiou]/.test(v.noun)?'an':'a'} ${v.noun}`;$('ans').setAttribute('aria-label',$('ans').placeholder);
  $('turf').innerHTML=v.art()+(v.crew?`<g class="mv follow">${v.crew()}</g>`:'')+`<g id="ball">${v.ball}</g>`;
  const s=get('s7:'+id,{});done=s.done||{};cur=s.cur||0;DR=[];$('chips').replaceChildren();show('start');hud(0,0);$('clock').textContent=SECS;place(0);scrollTo(0,0);$('hike').disabled=true;$('hike').textContent=`Loading ${v.nouns||v.noun+'s'}`;
  try{cache[id]=cache[id]||await fetch(`data/seven/${id}.json`).then(r=>{if(!r.ok)throw 0;return r.json()})}catch(e){if(k===id)$('hike').textContent='Couldn’t load. Refresh the page';return}
  if(k!==id||!v)return;
  P=cache[id].players;DR=cache[id].rounds;KEY=P.map(p=>norm(p[0]));ALT=P.map(p=>p[3]?norm(p[3]):'');SAME=new Map();KEY.forEach((x,i)=>{SAME.has(x)?SAME.get(x).push(i):SAME.set(x,[i])});
  $('hike').disabled=false;pick(cur<DR.length?cur:0);
}

function place(n,ballOnly){
  if(!v)return;shown=n;const [x,y]=v.pos[n],f=$('field'),s=f.clientHeight/T,w=1200*s;$('turf').style.width=w+'px';
  $('ball').style.transform=`translate(${x}px,${y}px)`;
  const c=v.wrapX?600:x,a=v.wrapX?.5:.42;
  $('turf').style.transform=`translateX(${w<f.clientWidth?0:-Math.max(0,Math.min(w-f.clientWidth,(v.wrapX&&f.clientWidth<520*s?x*.75+150:c)*s-f.clientWidth*a))}px)`;
  if(w<f.clientWidth){$('turf').style.width='100%';$('turf').setAttribute('preserveAspectRatio','xMidYMid slice')}else $('turf').setAttribute('preserveAspectRatio','xMinYMid slice');
  if(!ballOnly)for(const e of $('turf').querySelectorAll('.follow'))e.style.transform=`translate(${x}px,0px)`;
}
new ResizeObserver(()=>v&&place(shown)).observe($('field'));
function call(t,bad){const c=$('call');c.textContent=t;c.className='on'+(bad?' bad':'');clearTimeout(ct);ct=setTimeout(()=>c.className='',1900)}

// ---------- game ----------
function show(id){for(const s of['start','play','end'])$(s).hidden=s!==id}
function chips(){$('chips').replaceChildren(...DR.map((d,i)=>{const b=document.createElement('button'),st=done[d.id];b.textContent=i+1;b.className=st===7?'td':st!==undefined?'st':'';b.setAttribute('aria-current',i===cur);b.setAttribute('aria-label',`${v.round} ${i+1}${st===7?', won':st!==undefined?', lost':''}`);b.addEventListener('click',()=>pick(i));return b}))}
function pick(i){clearInterval(tick);cur=i;save();g=null;show('start');$('hike').textContent=v.go;hud(0,0);$('clock').textContent=SECS;$('clock').className='num';place(0);chips();scrollTo({top:0})}
function hud(n,miss){$('spot').textContent=v.at[n];$('down').textContent=miss>3?(v.downs?'Over':'0'):v.downs?ORD[miss]:4-miss}
function begin(){if(!DR.length)return;g={d:DR[cur],n:0,miss:0,used:[],over:false,busy:false};place(0);show('play');ask()}
function ask(){
  const p=g.d.plays[g.n],n=p.a.length;g.busy=false;
  $('pn').textContent=`${v.round} ${cur+1}, ${v.unit} ${g.n+1} of 7`+(g.n===6?': '+v.last:'');
  $('q').textContent=`Name ${/^[aeiou]/.test(v.noun)?'an':'a'} ${v.noun} ${v.that?'that':'who'} ${p.q}`;
  $('count').textContent=n===1?'Only 1 right answer':`${n.toLocaleString()} right answers`;
  $('used').textContent=g.used.length?'Already used: '+g.used.map(u=>P[u][0]).join(', '):'';
  $('msg').textContent='';$('ans').value='';suggest();status();clock();$('ans').disabled=false;$('ans').focus({preventScroll:true})
}
function status(){hud(g.n,g.miss);$('downs').innerHTML='<span>Misses</span>'+[0,1,2,3].map(i=>`<i class="${i<g.miss?'x':''}"></i>`).join('');$('downs').setAttribute('aria-label',g.miss+' misses on this question')}
function clock(){clearInterval(tick);const el=$('clock'),end=Date.now()+SECS*1000;const f=()=>{const s=Math.max(0,Math.ceil((end-Date.now())/1000));el.textContent=s;el.className='num'+(s<=5?' low':'');if(!s){clearInterval(tick);miss('The clock ran out.')}};f();tick=setInterval(f,200)}
function miss(t){if(!g||g.over||g.busy)return;g.miss++;status();
  if(g.miss>3)return finish(v.out,t);
  const left=4-g.miss;call(`${v.bad} ${v.downs?ORD[g.miss]+' down':left+(left===1?' try':' tries')+' left'}`,true);$('msg').className='bad';$('msg').textContent=`${t} ${left===1?'Last chance.':v.downs?ORD[g.miss]+' down.':left+' tries left.'}`;clock()}
function guess(i){
  if(!g||g.over||g.busy)return;const p=g.d.plays[g.n],ans=new Set(p.a),same=SAME.get(KEY[i])||[i];
  $('ans').value='';suggest();
  const used=[i,...same].find(x=>g.used.includes(x)),ok=ans.has(i)&&!g.used.includes(i)?i:same.find(x=>ans.has(x)&&!g.used.includes(x));
  if(used===i||(used!==undefined&&ok===undefined)){
    if(ans.has(used)&&p.a.every(x=>g.used.includes(x)))return finish(v.stuffed,`You needed ${P[used][0]}, but you already used that one on ${v.unit} ${g.used.indexOf(used)+1}.`);
    $('msg').className='bad';$('msg').textContent=`You already used ${P[used][0]} on ${v.unit} ${g.used.indexOf(used)+1}. Name another.`;$('ans').focus({preventScroll:true});return}
  if(ok===undefined)return miss(`${P[i][0]} doesn’t fit.`);
  const me=g;g.busy=true;clearInterval(tick);$('ans').disabled=true;g.used.push(ok);g.n++;g.miss=0;status();
  $('msg').className='';$('msg').textContent=`${P[ok][0]} is right.`;
  if(g.n===7){place(7,true);call(v.win);setTimeout(()=>g===me&&finish(v.win,''),1500);return}
  call(v.gain?`${P[ok][0]}, gain of ${v.gain[g.n-1]}`:P[ok][0]+' is right');place(g.n,true);setTimeout(()=>{if(g===me)place(me.n)},450);setTimeout(()=>{if(g===me)ask()},1700)
}
function finish(t,why){
  clearInterval(tick);g.over=true;const won=g.n===7,id=g.d.id;done[id]=Math.max(done[id]||0,g.n);save();
  if(!won)call(t,true);
  $('et').textContent=t;$('es').textContent=won?v.won:`${why?why+' ':''}${v.lose} You answered ${g.n} of 7.`;
  $('next').textContent=cur+1<DR.length?`Next ${v.round.toLowerCase()}`:`Back to ${v.round.toLowerCase()} 1`;
  $('log').replaceChildren(...g.d.plays.map((p,i)=>{const li=document.createElement('li'),a=(c,t)=>{const e=document.createElement(c?'span':'small');e.className=c;e.textContent=t;li.append(e)};
    a('n',i+1);const got=g.used[i],names=l=>l.map(x=>P[x][0]).join(', '),n=p.a.length;
    a(got!==undefined?'you':'you miss',got!==undefined?P[got][0]:i===g.n?'Stopped here':'Never got there');
    a('',`${cap(p.q)}. `+(n<=20?`${n===1?'Only answer':'All answers'}: ${names(p.a)}`:`${n.toLocaleString()} answers, like ${names(p.a.filter(x=>x!==got).slice(0,5))}`));const c=document.createElement('div');c.className='crowd';li.append(c);return li}));
  window.bkStreak&&window.bkStreak.show($('streak'));crowd(g);chips();show('end');scrollTo({top:0})
}

// ---------- what everyone answered (percentages only, never how many people played) ----------
const answerKey=i=>P[i][0].slice(0,100)+'|'+((P[i][1]+' '+P[i][2]).match(/\d{4}/)||[''])[0];
const driveKey=d=>{let h=7;for(const c of d.plays.map(p=>p.q).join('|'))h=(h*31+c.charCodeAt(0))>>>0;return d.id+'-'+h.toString(36)};  // changed questions start a fresh count
async function rpc(fn,body){const C=window.BK_CONFIG,r=await fetch(C.supabaseUrl+'/rest/v1/rpc/'+fn,{method:'POST',headers:{apikey:C.supabaseKey,'Content-Type':'application/json'},body:JSON.stringify(body)});if(!r.ok)throw Error(fn);return r.status===204?null:r.json()}
async function crowd(me){
  const C=window.BK_CONFIG,note=$('crowdnote'),picks=Array.from({length:7},(_,i)=>me.used[i]===undefined?null:answerKey(me.used[i]));note.textContent='';if(!C||!C.supabaseUrl||!C.supabaseKey)return;
  let rows;try{const d=driveKey(me.d);if(window.bkPid&&me.used.length)await rpc('drive_log',{p:window.bkPid,d,picks});rows=await rpc('drive_stats',{d,picks})||[]}catch(e){return}
  if(g!==me)return;
  note.textContent=rows.length?'Top answers from everyone who got each question right':'Top answers show up here once a few more people have played this one.';
  const box=[...document.querySelectorAll('#log .crowd')];
  me.d.plays.forEach((p,n)=>{const ok=new Map(p.a.map(i=>[answerKey(i),P[i][0]])),r=rows.filter(x=>x.play===n+1&&ok.has(x.answer)),show=r.filter(x=>x.top),mine=r.find(x=>x.answer===picks[n]);
    if(mine&&!show.includes(mine))show.push(mine);else if(r.length&&picks[n]&&!mine)show.push({answer:picks[n],pct:0});
    box[n].replaceChildren(...show.map(x=>{const e=document.createElement('div'),s=document.createElement('span'),b=document.createElement('b'),bar=document.createElement('i'),you=x.answer===picks[n],pc=Math.min(100,x.pct|0);if(you)e.className='me';s.textContent=(you?'You: ':'')+(ok.get(x.answer)||'');b.textContent=pc<1?'<1%':pc+'%';bar.style.setProperty('--w',pc+'%');e.append(s,b,bar);return e}))});
}

// ---------- answer box ----------
function suggest(){
  const q=norm($('ans').value),L=$('list');hits=[];sel=0;
  if(q.length>1){const a=[],b=[];for(let i=0;i<P.length&&a.length<7;i++){const x=KEY[i];if(x.startsWith(q))a.push(i);else if(b.length<7&&(x.includes(' '+q)||(ALT[i]&&(' '+ALT[i]).includes(' '+q))))b.push(i)}
    const exact=(SAME.get(q)||[]).slice(0,7);hits=[...new Set([...exact,...a,...b])].slice(0,7)}
  L.replaceChildren(...hits.map((i,n)=>{const li=document.createElement('li');li.id='o'+n;li.setAttribute('role','option');const s=document.createElement('span'),m=document.createElement('small');s.textContent=P[i][0];m.textContent=[P[i][2],P[i][1]].filter(Boolean).join(', ');li.append(s,m);li.addEventListener('pointerdown',e=>e.preventDefault());li.addEventListener('click',()=>guess(i));return li}));
  $('ans').setAttribute('aria-expanded',!!hits.length);mark()
}
function mark(){[...$('list').children].forEach((l,n)=>{l.setAttribute('aria-selected',n===sel);if(n===sel)l.scrollIntoView({block:'nearest'})});hits.length?$('ans').setAttribute('aria-activedescendant','o'+sel):$('ans').removeAttribute('aria-activedescendant')}
$('ans').addEventListener('input',suggest);
$('ans').addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(hits.length){sel=(sel+(e.key==='ArrowDown'?1:-1)+hits.length)%hits.length;mark()}}
  else if(e.key==='Enter'){e.preventDefault();if(hits.length)guess(hits[sel]);else if($('ans').value.trim()){$('msg').className='bad';$('msg').textContent='Can’t find that name. No miss, try the spelling again.'}}
  else if(e.key==='Escape'){$('ans').value='';suggest()}});
$('hike').addEventListener('click',begin);$('again').addEventListener('click',begin);
$('next').addEventListener('click',()=>pick((cur+1)%DR.length));
$('quit').addEventListener('click',()=>g&&!g.over&&!g.busy&&finish(v.out,'You gave it up.'));
$('copy').addEventListener('click',async()=>{const t=`${v.name} ${cur+1}: ${g.n===7?v.win:g.n+' of 7'}\n${'🟩'.repeat(g.n)}${g.n<7?'🟥'+'⬜'.repeat(6-g.n):v.end}\nhallofchaingame.com/seven-straight#${k}`;try{await navigator.clipboard.writeText(t);$('copy').textContent='Copied'}catch(e){$('copy').textContent='Couldn’t copy'}setTimeout(()=>$('copy').textContent='Copy result',1600)});
$('toall').addEventListener('click',e=>{e.preventDefault();location.hash=''});
// before it opens (config.js): only the opening time, then the page starts by itself
const wait=()=>{$('hub').querySelector('.sub').textContent='Opens tonight at midnight ET. A new game mode for every category: 7 questions, no repeat answers allowed.';const f=()=>window.bkSevenOpen()?location.reload():setTimeout(f,Math.min(6e4,Math.max(500,window.bkSevenAt-Date.now())));f()};
const route=()=>{const h=location.hash.slice(1);Object.hasOwn(V,h)?open(h):hub()};
if(window.bkSevenOpen&&!window.bkSevenOpen())wait();else{addEventListener('hashchange',route);route()}
}
