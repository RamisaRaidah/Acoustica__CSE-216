
import { useNavigate } from 'react-router-dom';
import { Typewriter } from "@/components/user/auth/Typewriter";
import "@/pages/home/Home.css";

import logo_img from '@/assets/images/deco/Logo.png';
import name_img from '@/assets/images/deco/Acoustica1.png';

function Home() {
    const navigate = useNavigate();

    return (
        <div className="home-container">

            <nav className="home-nav">
                <button onClick={() => navigate('/sign-up')}>
                    Sign Up
                </button>

                <button onClick={() => navigate('/sign-in')}>
                    Sign In
                </button>

                <button onClick={() => navigate('/about-us')}>
                    About Us
                </button>
            </nav>

            <div className="home-brand">
                <div className="home-title">
                    <img src={logo_img} id="logo" alt="Acoustica Logo" />
                    <img src={name_img} id="acoustica" alt="Acoustica" />
                </div>

                <div className="home-subtitle">
                    Where The Acoustic Mind Finds Its Rhythm
                </div>
            </div>

            <div className="home-left">
                <Typewriter
                    lines={["Dance to the", "rhythm of", "your heart"]}
                />
            </div>
        </div>
    );
}

export default Home;
