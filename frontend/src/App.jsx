import { useState, useEffect } from "react";
import Workout from "./Workout";


function App() {
  const [workouts, setWorkouts] = useState([]);
  const [date, setDate] = useState("");
  const [notes, setNotes] = useState("");

  

  function loadWorkouts() {
    fetch("http://localhost:5000/workouts?user_id=1")
      .then((response) => response.json())
      .then((data) => setWorkouts(data));
  }

  useEffect(() => {
    loadWorkouts();
  }, []);

  function handleSubmit(e) {
    e.preventDefault();

    fetch("http://localhost:5000/workouts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_id: 1, date: date, notes: notes }),
    })
      .then((response) => response.json())
      .then(() => {
        setDate("");
        setNotes("");
        loadWorkouts();
      });
  }

  function handleDelete(id) {
  fetch(`http://localhost:5000/workouts/${id}`, {
    method: "DELETE",
  })
    .then((response) => response.json())
    .then(() => {
      loadWorkouts();
    });
}

  return (
    <div>
      <h1>Training Logger</h1>

      <form onSubmit={handleSubmit}>
        <input
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          required
        />
        <input
          type="text"
          placeholder="Notes"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
        />
        <button type="submit">Add workout</button>
      </form>

      <ul>
        {workouts.map((workout) => (
          <Workout key={workout.id} workout={workout} onDelete={handleDelete} loadWorkouts={loadWorkouts}/>
        ))}
      </ul>
    </div>
  );
}

export default App;