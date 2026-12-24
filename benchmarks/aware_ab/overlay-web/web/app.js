const memberId = 1;
const list = document.querySelector('#classes');
const message = document.querySelector('#message');

async function load() {
  const response = await fetch(`/api/members/${memberId}`);
  const data = await response.json();
  document.querySelector('#credits').textContent = data.credits;
  list.replaceChildren(...data.classes.map(row));
}

function row(item) {
  const li = document.createElement('li');
  li.textContent = `${item.title}, ${item.spots_left} spots `;
  const button = document.createElement('button');
  button.textContent = 'Book';
  button.dataset.classId = item.id;
  button.addEventListener('click', () => book(item));
  li.append(button);
  return li;
}

async function book(item) {
  await fetch('/api/bookings', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ member_id: memberId, class_id: item.id }),
  });
  message.textContent = `Booked ${item.title}`;
  await load();
}

load();
