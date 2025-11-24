async function load(){
  const params = new URLSearchParams(window.location.search);
  const sid = params.get('sid');
  const res = await fetch('/api/surveys/'+sid+'/results');
  const data = await res.json();
  document.getElementById('results').innerText = JSON.stringify(data, null, 2);
}
load();
