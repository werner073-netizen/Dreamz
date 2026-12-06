"""Generate an original two-joint skeletal animation prototype.
Not a production humanoid rig or a drop-in replacement for existing clips.
"""
import json, struct, math, argparse
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--output",type=Path,default=Path("dreamz-motion-prototype"))
args=p.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
for name,amp,cycles in [("idle",.08,1),("walk",.45,2),("run",.8,3),("jump",.6,1)]:
    times=[i/12 for i in range(25)]
    rotations=[]
    for t in times:
        a=amp*math.sin(math.pi*t*cycles)
        rotations.extend([math.sin(a/2),0,0,math.cos(a/2)])
    data=struct.pack("<"+"f"*(len(times)+len(rotations)),*(times+rotations))
    doc={"asset":{"version":"2.0","generator":"Dreamz original motion prototype"},
         "scene":0,"scenes":[{"nodes":[0]}],
         "nodes":[{"name":"Root","children":[1]},{"name":"Spine","translation":[0,1,0]}],
         "buffers":[{"byteLength":len(data)}],
         "bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(times)*4},{"buffer":0,"byteOffset":len(times)*4,"byteLength":len(rotations)*4}],
         "accessors":[{"bufferView":0,"componentType":5126,"count":len(times),"type":"SCALAR","min":[0],"max":[2]},{"bufferView":1,"componentType":5126,"count":len(times),"type":"VEC4"}],
         "animations":[{"name":name,"samplers":[{"input":0,"output":1,"interpolation":"LINEAR"}],"channels":[{"sampler":0,"target":{"node":1,"path":"rotation"}}]}]}
    j=json.dumps(doc,separators=(",",":")).encode()
    j+=b" "*((-len(j))%4)
    body=struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(data),b"BIN\x00")+data
    (args.output/(name+".glb")).write_bytes(struct.pack("<4sII",b"glTF",2,12+len(body))+body)
