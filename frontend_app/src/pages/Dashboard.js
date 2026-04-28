import "../Dashboard.css";

function Dashboard() {
return (
<div className="dashboard-container">

{/* Sidebar */}
<div className="sidebar">
<h1 className="logo">NS Hospital</h1>

<ul>
<li>🏠 Dashboard</li>
<li>👨‍⚕ Doctors</li>
<li>🧑 Patients</li>
<li>📅 Appointments</li>
<li>💊 Pharmacy</li>
<li>📋 Reports</li>
</ul>
</div>

{/* Main */}
<div className="main-content">
<h2>Dashboard</h2>

<div className="stats">

<div className="card">
<h3>👨‍⚕ Doctors</h3>
<p>42 Available</p>
</div>

<div className="card">
<h3>🧑 Patients</h3>
<p>128 Active</p>
</div>

<div className="card">
<h3>📅 Appointments</h3>
<p>25 Today</p>
</div>

</div>

<div className="welcome-box">
<h2>Welcome to NS Hospital Management</h2>
<p>
Manage doctors, patients, appointments and pharmacy records.
</p>
</div>

</div>

</div>
);
}

export default Dashboard;