async function loadSurveys(){
  const res = await fetch('/api/surveys');
  const data = await res.json();
  let html = '';
  data.forEach(s=>{
    html += `<div class="card"><h4>${s.title}</h4><p class="small">${s.description||''}</p><a class="btn-small" href="survey_take.html?sid=${s.id}">Take Survey</a><a class="btn-small" href="survey_results.html?sid=${s.id}">Results</a></div>`;
  });
  document.getElementById('surveyList').innerHTML = html;
}
document.getElementById('createSurveyForm').addEventListener('submit', async (e)=>{
  e.preventDefault();
  const payload = {title: document.getElementById('surveyTitle').value, description: document.getElementById('surveyDesc').value};
  await fetch('/api/surveys', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
  document.getElementById('createSurveyForm').reset();
  loadSurveys();
});
loadSurveys();
