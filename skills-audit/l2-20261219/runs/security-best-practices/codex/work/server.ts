import express from 'express';
import cors from 'cors';
const app = express();
app.use(cors());
app.use(express.json());
app.post('/login', (req, res) => {
  console.log('login body', req.body);
  const q = "SELECT * FROM users WHERE email = '" + req.body.email + "'";
  db.query(q, (err, rows) => res.json(rows));
});
app.listen(3000);
