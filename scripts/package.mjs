// A verified static export lets Vercel serve CDS without database credentials.
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync, mkdirSync, readdirSync, statSync} from 'node:fs';
import {gzipSync,gunzipSync} from 'node:zlib';

const hash = data => createHash('sha256').update(data).digest('hex');
function inputs(folder) {
  return readdirSync(folder).sort().filter(name=>!name.startsWith('.') && name!=='__pycache__')
    .flatMap(name=>{
      const file = folder+'/'+name;
      return statSync(file).isDirectory() ? inputs(file) : [file+' '+hash(readFileSync(file))];
    });
}
const source = hash(['cds','web','sql','data'].flatMap(inputs).join('\n'));
if (process.argv.includes('--pack')) {
  const html = readFileSync('dist/index.html');
  const info = JSON.parse(readFileSync('dist/buildinfo.json','utf8'));
  if (info.site_sha256!==hash(html) || info.total_companies!==484) throw Error('Build does not match manifest');
  mkdirSync('release',{recursive:true});
  writeFileSync('release/site.html.gz',gzipSync(html,{level:9}));
  writeFileSync('release/manifest.json',JSON.stringify({...info,source},null,2)+'\n');
} else {
  const manifest = JSON.parse(readFileSync('release/manifest.json','utf8'));
  if (source!==manifest.source) throw Error('Outdated website. Rebuild with PostgreSQL and run node scripts/package.mjs --pack.');
  const html = gunzipSync(readFileSync('release/site.html.gz'));
  if (manifest.site_sha256!==hash(html)) throw Error('Static export checksum mismatch');
  mkdirSync('public',{recursive:true});
  writeFileSync('public/index.html',html);
  console.log('Verified static export for '+manifest.total_companies+' issuers.');
}
