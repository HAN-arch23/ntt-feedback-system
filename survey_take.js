async function load(){
  const params = new URLSearchParams(window.location.search);
  const sid = params.get('sid');
  const res = await fetch('/api/surveys/'+sid+'/questions');
  const qs = await res.json();
  document.getElementById('questions').innerHTML = qs.map(q=>`<div class="small"><label>${q.question}</label><input data-qid="${q.id}" class="qinput"></div>`).join('');
  document.getElementById('submitSurvey').addEventListener('click', async ()=>{
    const inputs = document.querySelectorAll('.qinput');
    const responses = Array.from(inputs).map(i=>({question_id: i.dataset.qid, answer: i.value}));
    await fetch('/api/surveys/'+sid+'/submit', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({responses, respondent: 'anonymous'})});
    alert('Submitted');
    window.location.href='survey.html';
  });
}
load();
