import {useEffect} from "react";
import {api} from "../services/api";
export default function(){
useEffect(()=>{let ws=new WebSocket("ws://localhost:8000/appointments/ws"); ws.onmessage=e=>alert(e.data)},[]);
return(<button onClick={()=>api("/appointments",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({doctor_id:1,patient_id:1})})}>Book</button>)}