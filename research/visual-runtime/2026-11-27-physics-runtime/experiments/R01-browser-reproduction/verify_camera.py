"""R01 actual WebGL2 validation; original R00 remains byte-identical.
Run: xvfb-run -a python verify_camera.py R00.html --chromium /usr/bin/chromium --output out
On a real desktop omit xvfb-run. Use --hardware to avoid requesting software ANGLE.
"""
import argparse, hashlib, io, json, platform
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops

BLOB='48c9e539570f08d04c3ac77b12d8e41934ca8607'
ANCHOR=' requestAnimationFrame(draw);\n }catch(e)'
HOOK=' window.__r01Snapshot=()=>({particles:Array.from(f.particles),metric:{...metric},running,projection,pending:pending.map(p=>p.slice())});\n requestAnimationFrame(draw);\n }catch(e)'
FLAGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(); p.add_argument('html',type=Path); p.add_argument('--chromium',default=None); p.add_argument('--output',type=Path,default=Path('out')); p.add_argument('--hardware',action='store_true'); a=p.parse_args()
 raw=a.html.read_bytes(); blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(); assert blob==BLOB
 src=raw.decode(); assert src.count(ANCHOR)==1
 hooked=src.replace(ANCHOR,HOOK); a.output.mkdir(parents=True,exist_ok=True)
 evidence={'sourceBlob':blob,'sourceSHA256':sha(raw),'hookedSHA256':sha(hooked.encode()),'platform':platform.platform(),'flags':[] if a.hardware else FLAGS,'headless':False,'errors':[],'checks':{}}
 def record(page,name):
  page.bring_to_front(); page.evaluate('() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))'); data=page.locator('#view').screenshot(path=str(a.output/(name+'.png'))); image=Image.open(io.BytesIO(data)).convert('RGB'); bright=sum(r>130 and g>150 and b>160 for r,g,b in image.getdata()); return image,{'sha256':sha(data),'size':list(image.size),'brightPixels':bright}
 def click(page,id): page.locator('#'+id).evaluate('(el)=>el.click()')
 def prepare(page):
  page.bring_to_front(); click(page,'pause') if page.locator('#pause').inner_text()=='暂停' else None
  click(page,'reset'); click(page,'jet')
  for _ in range(8): click(page,'step')
 def snap(page): return page.evaluate('()=>window.__r01Snapshot()')
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=a.chromium,headless=False,args=['--no-sandbox']+evidence['flags']); evidence['browser']=browser.version
  def openpage(html):
   page=browser.new_page(viewport={'width':1120,'height':1000},device_scale_factor=1); page.on('pageerror',lambda exc:evidence['errors'].append(str(exc))); page.set_content(html,wait_until='load'); page.wait_for_function("document.querySelector('#status').textContent !== 'Initializing'"); return page
  orig=openpage(src); evidence['initialStatus']=orig.locator('#status').inner_text(); click(orig,'test'); evidence['numeric']=json.loads(orig.locator('#report').inner_text()); evidence['checks']['numeric7']=evidence['numeric']['pass']
  gpu=orig.evaluate('''()=>{let g=document.getElementById('view').getContext('webgl2',{antialias:true,alpha:false});if(!g)return null;let e=g.getExtension('WEBGL_debug_renderer_info'),p=g.getParameter(g.CURRENT_PROGRAM);return {version:g.getParameter(g.VERSION),renderer:g.getParameter(g.RENDERER),unmasked:e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):null,depthBits:g.getParameter(g.DEPTH_BITS),linked:p?g.getProgramParameter(p,g.LINK_STATUS):false,compiled:p?g.getAttachedShaders(p).map(s=>g.getShaderParameter(s,g.COMPILE_STATUS)):[],error:g.getError()}}'''); evidence['gpu']=gpu
  if not gpu or not gpu['linked']:
   evidence['status']='BLOCKED'; (a.output/'evidence.json').write_text(json.dumps(evidence,indent=2)+'\n'); browser.close(); return
  evidence['checks']['shaderCompileLink']=gpu['linked'] and gpu['compiled']==[True,True] and gpu['error']==0
  prepare(orig); _,evidence['immutableFrame']=record(orig,'immutable'); evidence['checks']['immutableNonblank']=evidence['immutableFrame']['brightPixels']>100; orig.close()
  A=openpage(hooked); B=openpage(hooked); prepare(A); prepare(B); s0=snap(A); b0=snap(B); evidence['checks']['identicalStart']=s0==b0 and s0['metric']['step']==8 and not s0['running']; im0,evidence['before']=record(A,'before');
  A.evaluate("()=>{document.getElementById('yaw').value=103;document.getElementById('pitch').value=31}"); im1,evidence['after']=record(A,'after'); s1=snap(A); evidence['checks']['cameraStateInvariant']=s0==s1; diff=ImageChops.difference(im0,im1); evidence['changedPixels']=sum(any(p) for p in diff.getdata()); evidence['checks']['cameraFrameChanged']=evidence['changedPixels']>1000 and evidence['after']['brightPixels']>100
  click(A,'step'); click(B,'step'); s2=snap(A); b2=snap(B); evidence['checks']['nextStepInvariant']=s2==b2 and s2['metric']['step']==9; evidence['maxTracerDeltaAfterStep']=max(abs(x-y) for x,y in zip(s2['particles'],b2['particles'])); evidence['tracerCount']=len(s2['particles'])//3; evidence['beforeMetric']=s0['metric']; evidence['afterCameraMetric']=s1['metric']; evidence['nextMetric']=s2['metric'];
  click(A,'opposite'); evidence['checks']['oppositeQueued']=len(snap(A)['pending'])==1 and snap(A)['pending'][0][3]==-1; click(A,'step'); evidence['checks']['oppositeStep']=snap(A)['metric']['step']==10 and not snap(A)['pending']; click(A,'projection'); click(A,'step'); s3=snap(A); evidence['checks']['projectionToggle']=not s3['projection'] and s3['metric']['before']==s3['metric']['after']; click(A,'reset'); evidence['checks']['reset']=snap(A)['metric']['step']==0 and not snap(A)['pending']; click(A,'pause'); A.wait_for_function('window.__r01Snapshot().metric.step>0'); click(A,'pause'); evidence['checks']['resumePause']=not snap(A)['running'] and snap(A)['metric']['step']>0
  evidence['checks']['noPageErrors']=not evidence['errors']; evidence['status']='BROWSER_TESTED' if all(evidence['checks'].values()) else 'FAIL'; browser.close()
 (a.output/'evidence.json').write_text(json.dumps(evidence,indent=2)+'\n'); print(json.dumps(evidence,indent=2))
if __name__=='__main__': main()
