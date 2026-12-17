import fs from 'fs';
import {feature} from 'topojson-client';
import {geoAlbersUsa, geoPath} from 'd3-geo';
const us=JSON.parse(fs.readFileSync('node_modules/us-atlas/states-albers-10m.json'));
const st=feature(us,us.objects.states);
const path=geoPath(); // already projected 975x610
const out={};
for(const f of st.features){ if(!f.properties.name) continue; const d=path(f); const c=path.centroid(f); const a=path.area(f); out[f.properties.name]={d:d.replace(/(\d+\.\d)\d+/g,'$1'),c:c.map(v=>Math.round(v)),a:Math.round(a)}; }
fs.writeFileSync('states.json',JSON.stringify(out));
console.log(Object.keys(out).length, fs.statSync('states.json').size);
