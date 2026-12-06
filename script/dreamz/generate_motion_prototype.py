"""Generate an original articulated humanoid motion prototype.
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
         "nodes":[{"name":"Root","children":[1,7,9]},{"name":"Spine","translation":[0,1,0],"children":[2,3,5]},{"name":"Head","translation":[0,.55,0]},{"name":"LeftUpperArm","translation":[-.25,.4,0],"children":[4]},{"name":"LeftForeArm","translation":[-.35,0,0]},{"name":"RightUpperArm","translation":[.25,.4,0],"children":[6]},{"name":"RightForeArm","translation":[.35,0,0]},{"name":"LeftUpperLeg","translation":[-.15,.9,0],"children":[8]},{"name":"LeftLowerLeg","translation":[0,-.45,0]},{"name":"RightUpperLeg","translation":[.15,.9,0],"children":[10]},{"name":"RightLowerLeg","translation":[0,-.45,0]}],
         "buffers":[{"byteLength":len(data)}],
         "bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(times)*4},{"buffer":0,"byteOffset":len(times)*4,"byteLength":len(rotations)*4}],
         "accessors":[{"bufferView":0,"componentType":5126,"count":len(times),"type":"SCALAR","min":[0],"max":[2]},{"bufferView":1,"componentType":5126,"count":len(times),"type":"VEC4"}],
         "animations":[{"name":name,"samplers":[{"input":0,"output":1,"interpolation":"LINEAR"}],"channels":[{"sampler":0,"target":{"node":1,"path":"rotation"}}]}]}
    # Independent joint tracks; prototype hierarchy has no skinned mesh yet.
    for node,scale,phase in [(2,.15,0),(3,.7,0),(4,.35,1),(5,.7,math.pi),(6,.35,math.pi+1),(7,1,math.pi),(8,.6,1),(9,1,0),(10,.6,math.pi+1)]:
        values=[]
        for t in times:
            a=amp*scale*math.sin(math.pi*t*cycles+phase)
            if node in (4,6,8,10): a=abs(a) * (-1 if node in (4,6) else 1)
            values.extend([math.sin(a/2),0,0,math.cos(a/2)])
        offset=len(data)
        data+=struct.pack("<"+"f"*len(values),*values)
        view=len(doc["bufferViews"])
        doc["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":len(values)*4})
        acc=len(doc["accessors"])
        doc["accessors"].append({"bufferView":view,"componentType":5126,"count":len(times),"type":"VEC4"})
        anim=doc["animations"][0]
        sampler=len(anim["samplers"])
        anim["samplers"].append({"input":0,"output":acc,"interpolation":"LINEAR"})
        anim["channels"].append({"sampler":sampler,"target":{"node":node,"path":"rotation"}})
    # Anatomical rest pose and overlapping rounded limb geometry.
    rest={1:[0,1.02,0],2:[0,.48,0],3:[-.22,.34,0],4:[0,-.30,0],5:[.22,.34,0],6:[0,-.30,0],7:[-.105,.91,0],8:[0,-.43,0],9:[.105,.91,0],10:[0,-.43,0]}
    for k,v in rest.items(): doc["nodes"][k]["translation"]=v
    shapes=[(.16,.12,.11,0,.94,0),(.21,.29,.12,0,.20,0),(.115,.16,.11,0,.08,0),(.085,.20,.085,0,-.15,0),(.065,.19,.065,0,-.13,0),(.085,.20,.085,0,-.15,0),(.065,.19,.065,0,-.13,0),(.10,.27,.10,0,-.20,0),(.075,.27,.09,0,-.20,.025),(.10,.27,.10,0,-.20,0),(.075,.27,.09,0,-.20,.025)]
    # Rigid articulated geometry; skinning remains a separate milestone.
    # This is a visible articulated mannequin, not a deformable skin.
    for i,node in enumerate(doc["nodes"]):
        sx,sy,sz,cx,cy,cz=shapes[i]
        verts=[]
        normals=[]
        indices=[]
        rings,segments=16,24
        parts=[(sx,sy,sz,cx,cy,cz)]
        if i in (4,6):
            parts.append((.052,.075,.035,0,-.32,0))
            for finger in range(4):
                parts.append((.012,.043-(abs(finger-1.5)*.004),.014,(finger-1.5)*.023,-.395,0))
            parts.append((.018,.042,.018,.052 if i==4 else -.052,-.32,.022))
        if i in (8,10): parts.append((.085,.065,.15,0,-.45,.065))
        if i==2:
            parts.append((.075,.10,.075,0,-.09,0))
            parts.append((.075,.075,.085,0,.015,.035))
            parts.append((.025,.038,.035,0,.075,.102))
        if i==1:
            parts.append((.145,.17,.105,0,.025,0))
        for sx,sy,sz,cx,cy,cz in parts:
            base=len(verts)
            for r in range(rings+1):
                theta=math.pi*r/rings
                for s in range(segments+1):
                    phi=2*math.pi*s/segments
                    x,y,z=math.sin(theta)*math.cos(phi),math.cos(theta),math.sin(theta)*math.sin(phi)
                    verts.append((cx+sx*x,cy+sy*y,cz+sz*z))
                    n=(x/sx,y/sy,z/sz)
                    length=math.sqrt(sum(v*v for v in n))
                    normals.append(tuple(v/length for v in n))
            for r in range(rings):
                for s in range(segments):
                    a=base+r*(segments+1)+s
                    b=a+segments+1
                    indices.extend([a,a+1,b,b,a+1,b+1])
        def accessor(values,fmt,typ,component,target,bounds=False):
            global data
            flat=[v for xyz in values for v in xyz] if typ=="VEC3" else values
            raw=struct.pack("<"+str(len(flat))+fmt,*flat)
            off=len(data)
            data+=raw
            view=len(doc["bufferViews"])
            doc["bufferViews"].append({"buffer":0,"byteOffset":off,"byteLength":len(raw),"target":target})
            acc=len(doc["accessors"])
            entry={"bufferView":view,"componentType":component,"count":len(values),"type":typ}
            if bounds:
                entry.update(min=[min(v[k] for v in values) for k in range(3)],max=[max(v[k] for v in values) for k in range(3)])
            doc["accessors"].append(entry)
            return acc
        pos=accessor(verts,"f","VEC3",5126,34962,True)
        normal=accessor(normals,"f","VEC3",5126,34962)
        idx=accessor(indices,"H","SCALAR",5123,34963)
        meshes=doc.setdefault("meshes",[])
        node["mesh"]=len(meshes)
        meshes.append({"primitives":[{"attributes":{"POSITION":pos,"NORMAL":normal},"indices":idx,"material":i%2}]})
    # Preserve the animated hierarchy and bind a separate mesh node to it.
    # Each anatomical shell has blended weights near its proximal joint.
    parents={child:i for i,node in enumerate(doc["nodes"]) for child in node.get("children",[])}
    world=[]
    for i,node in enumerate(doc["nodes"]):
        t=node.get("translation",[0,0,0])
        p=world[parents[i]] if i in parents else [0,0,0]
        world.append([p[k]+t[k] for k in range(3)])
    def append_accessor(raw,component,count,typ,target=None):
        global data
        data+=b"\\x00"*((-len(data))%4)
        view={"buffer":0,"byteOffset":len(data),"byteLength":len(raw)}
        if target: view["target"]=target
        vi=len(doc["bufferViews"])
        doc["bufferViews"].append(view)
        data+=raw
        ai=len(doc["accessors"])
        doc["accessors"].append({"bufferView":vi,"componentType":component,"count":count,"type":typ})
        return ai
    matrices=[]
    for x,y,z in world:
        matrices.extend([1,0,0,0,0,1,0,0,0,0,1,0,-x,-y,-z,1])
    ibm=append_accessor(struct.pack("<176f",*matrices),5126,11,"MAT4")
    doc["skins"]=[{"joints":list(range(11)),"skeleton":0,"inverseBindMatrices":ibm}]
    for i,mesh in enumerate(doc["meshes"]):
        prim=mesh["primitives"][0]
        acc=doc["accessors"][prim["attributes"]["POSITION"]]
        view=doc["bufferViews"][acc["bufferView"]]
        off=view["byteOffset"]
        local=list(struct.iter_unpack("<3f",data[off:off+view["byteLength"]]))
        globalpos=[tuple(v[k]+world[i][k] for k in range(3)) for v in local]
        raw=struct.pack("<"+str(len(local)*3)+"f",*(v for xyz in globalpos for v in xyz))
        data=data[:off]+raw+data[off+len(raw):]
        acc["min"]=[min(v[k] for v in globalpos) for k in range(3)]
        acc["max"]=[max(v[k] for v in globalpos) for k in range(3)]
        joints=[]; weights=[]
        for x,y,z in local:
            parent=parents.get(i,i)
            blend=max(0,min(.5,(y+.08)*3)) if i in (3,4,5,6,7,8,9,10) else 0
            joints.extend([i,parent,0,0])
            weights.extend([1-blend,blend,0,0])
        prim["attributes"]["JOINTS_0"]=append_accessor(bytes(joints),5121,len(local),"VEC4",34962)
        prim["attributes"]["WEIGHTS_0"]=append_accessor(struct.pack("<"+str(len(weights))+"f",*weights),5126,len(local),"VEC4",34962)
        del doc["nodes"][i]["mesh"]
        doc["scenes"][0]["nodes"].append(len(doc["nodes"]))
        doc["nodes"].append({"name":"Skin_"+str(i),"mesh":i,"skin":0})
    doc["materials"]=[{"pbrMetallicRoughness":{"baseColorFactor":[.38,.32,.91,1],"metallicFactor":0,"roughnessFactor":.8}},{"pbrMetallicRoughness":{"baseColorFactor":[.79,.98,.27,1],"metallicFactor":0,"roughnessFactor":.8}}]
    # Root translation distinguishes locomotion and jumping from idle.
    positions=[]
    for t in times:
        phase=math.pi*t*cycles
        y=.32*max(0,math.sin(math.pi*t/2)) if name=="jump" else (.035 if name=="walk" else .07 if name=="run" else .005)*math.sin(phase)**2
        positions.extend([0,y,0])
    off=len(data)
    data+=struct.pack("<"+"f"*len(positions),*positions)
    view=len(doc["bufferViews"])
    doc["bufferViews"].append({"buffer":0,"byteOffset":off,"byteLength":len(positions)*4})
    acc=len(doc["accessors"])
    doc["accessors"].append({"bufferView":view,"componentType":5126,"count":len(times),"type":"VEC3"})
    anim=doc["animations"][0]
    sampler=len(anim["samplers"])
    anim["samplers"].append({"input":0,"output":acc,"interpolation":"LINEAR"})
    anim["channels"].append({"sampler":sampler,"target":{"node":0,"path":"translation"}})
    doc["buffers"][0]["byteLength"]=len(data)
    j=json.dumps(doc,separators=(",",":")).encode()
    j+=b" "*((-len(j))%4)
    body=struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(data),b"BIN\x00")+data
    (args.output/(name+".glb")).write_bytes(struct.pack("<4sII",b"glTF",2,12+len(body))+body)
