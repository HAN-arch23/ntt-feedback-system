document.getElementById('loginForm').addEventListener('submit', async (e)=>{
  e.preventDefault();
  const payload = {username: document.getElementById('username').value, password: document.getElementById('password').value};
  const res = await fetch('/api/login', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
  const data = await res.json();
  if(data.status === 'success'){
    // simple client-side redirect
    window.location.href = 'dashboard.html';
  } else {
    document.getElementById('loginMsg').innerText = 'Invalid credentials';
  }
});
