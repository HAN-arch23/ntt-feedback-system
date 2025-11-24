document.getElementById('feedbackForm').addEventListener('submit', async (e)=>{
  e.preventDefault();
  const payload = {
    name: document.getElementById('name').value,
    department: document.getElementById('department').value,
    category: document.getElementById('category').value,
    message: document.getElementById('message').value
  };
  const res = await fetch('/api/submit', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
  const data = await res.json();
  document.getElementById('responseMessage').innerText = data.message;
  document.getElementById('feedbackForm').reset();
});
