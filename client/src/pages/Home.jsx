import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

export default function Home() {
  const { user } = useAuth();
  return (
    <section className="hero">
      <h1>Fresh groceries, <span>delivered to your door.</span></h1>
      <p className="muted">
        {user ? `Welcome back, ${user.name.split(' ')[0]}!` : 'Create an account to start shopping with FreshCart.'}
      </p>
      <div className="row center">
        {user ? (
          <Link className="btn" to="/profile">Go to my profile</Link>
        ) : (
          <>
            <Link className="btn" to="/register">Get started</Link>
            <Link className="btn btn-outline" to="/login">I already have an account</Link>
          </>
        )}
      </div>
    </section>
  );
}
