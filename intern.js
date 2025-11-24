document.getElementById('internForm').addEventListener('submit', async (e)=>{
  e.preventDefault();
  const message = document.getElementById('internMessage').value;
  const res = await fetch('/api/submit_intern', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({message})});
  const data = await res.json();
  document.getElementById('internResponse').innerText = data.message;
  document.getElementById('internForm').reset();
});
