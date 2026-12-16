import { useState } from "react";

// Empty input -> null (Postgres stores "no value"); otherwise "3" -> 3.
function toNumberOrNull(value) {
  return value === "" ? null : Number(value);
}

function Workout({ workout, onDelete }) {
  const [entries, setEntries] = useState([]);
  const [showEntries, setShowEntries] = useState(false);
  const [exerciseName, setExerciseName] = useState("");
  const [sets, setSets] = useState("");
  const [reps, setReps] = useState("");
  const [weight, setWeight] = useState("");
  const [notes, setNotes] = useState("");

  function loadEntries() {
    fetch(`http://localhost:5000/workouts/${workout.id}/entries`)
      .then((response) => response.json())
      .then((data) => setEntries(data));
  }

  function handleClick() {
    loadEntries();
    setShowEntries(!showEntries);
  }

  function addEntry(e) {
    e.preventDefault();

    fetch(`http://localhost:5000/workouts/${workout.id}/entries`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        exercise_name: exerciseName,
        sets: toNumberOrNull(sets),
        reps: toNumberOrNull(reps),
        weight: toNumberOrNull(weight),
        notes: notes === "" ? null : notes,
      }),
    })
      .then((response) => response.json())
      .then(() => {
        setExerciseName("");
        setSets("");
        setReps("");
        setWeight("");
        setNotes("");
        loadEntries();
      });
  }

  return (
    <li>
      {workout.date} — {workout.notes}
      <button onClick={handleClick}>
        {showEntries ? "Hide entries" : "Show entries"}
      </button>
      <button onClick={() => onDelete(workout.id)}>Delete</button>

      {showEntries && (
        <>
          <form onSubmit={addEntry}>
            <input
              type="text"
              value={exerciseName}
              placeholder="Name"
              onChange={(e) => setExerciseName(e.target.value)}
              required
            />
            <input
              type="number"
              value={sets}
              placeholder="Sets"
              onChange={(e) => setSets(e.target.value)}
            />
            <input
              type="number"
              value={reps}
              placeholder="Reps"
              onChange={(e) => setReps(e.target.value)}
            />
            <input
              type="number"
              value={weight}
              placeholder="Weight"
              onChange={(e) => setWeight(e.target.value)}
            />
            <input
              type="text"
              value={notes}
              placeholder="Notes"
              onChange={(e) => setNotes(e.target.value)}
            />
            <button type="submit">Add Entry</button>
          </form>

          <ul>
            {entries.map((entry) => (
              <li key={entry.id}>
                {entry.exercise_name}
                {entry.sets != null && entry.reps != null && ` — ${entry.sets}x${entry.reps}`}
                {entry.weight != null && ` — ${entry.weight} kg`}
                {entry.notes && ` — ${entry.notes}`}
              </li>
            ))}
          </ul>
        </>
      )}
    </li>
  );
}

export default Workout;
