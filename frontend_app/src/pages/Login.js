import { useState } from "react";
import { useNavigate } from "react-router-dom";
import "../Login.css";

function Login() {

const [username,setUsername]=useState("");
const [password,setPassword]=useState("");
const [error,setError]=useState("");

const navigate = useNavigate();

const handleLogin=()=>{

if(username==="admin" && password==="Nivetha@1998"){
navigate("/dashboard");
}
else{
setError("Invalid credentials");
}

};

return(
<div className="login-page">

<div className="login-box">
<h1>🏥 NS Hospital</h1>
<h2>Staff Login</h2>

<input
type="text"
placeholder="Username"
value={username}
onChange={(e)=>setUsername(e.target.value)}
/>

<input
type="password"
placeholder="Password"
value={password}
onChange={(e)=>setPassword(e.target.value)}
/>

<button onClick={handleLogin}>
Login
</button>

{error && <p className="error">{error}</p>}

<p className="hint">
Demo Login: admin / 1234
</p>

</div>

</div>
)

}

export default Login;