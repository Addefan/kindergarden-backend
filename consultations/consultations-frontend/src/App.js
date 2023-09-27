import {Button} from "react-bootstrap";

function App() {
    return (
        <div className="App">
            <header className="App-header">
                <p className="text-center">Инициализация React подприложения</p>
                <Button as="a" variant="primary">
                    Button as link
                </Button>
            </header>
        </div>
    );
}

export default App;
