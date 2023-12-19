import React from 'react';
import "./styles.css"

const Loader = () => (
    <div className="d-flex justify-content-center">
        <div className="spinner-border custom-style" role="status">
            <span className="visually-hidden">Loading...</span>
        </div>
    </div>
);

export default Loader;
