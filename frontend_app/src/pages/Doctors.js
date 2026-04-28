import {useState,useEffect} from "react";
import {api} from "../services/api";
export default function(){
const[d,sd]=useState([]); const[s,ss]=useState("");
useEffect(()=>{api("/doctors?search="+s).then(sd)},[s]);
return(<div>
<h2>Doctors</h2>
<input onChange={e=>ss(e.target.value)} placeholder="search"/>
{d.map(x=><div key={x.id}>{x.name} - {x.availability}</div>)}
</div>)}