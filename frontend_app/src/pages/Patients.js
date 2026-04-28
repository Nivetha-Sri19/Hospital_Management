import {useEffect,useState} from "react";
import {api} from "../services/api";
export default function(){
const[d,sd]=useState([]);
useEffect(()=>{api("/patients").then(sd)},[]);
return(<div>{d.map(x=><div key={x.id}>{x.name}</div>)}</div>)}
