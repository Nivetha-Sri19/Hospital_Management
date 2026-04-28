const BASE="http://localhost:8000";
export const api=(u,o={})=>fetch(BASE+u,o).then(r=>r.json());
