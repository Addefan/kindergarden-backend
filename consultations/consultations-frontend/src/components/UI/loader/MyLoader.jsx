import React from 'react';
import "./styles.css"

import {Spinner} from "react-bootstrap";

const Loader = () => (
    <div className="d-flex justify-content-center">
        <Spinner animation="border" className="custom-style"/>
    </div>
);

export default Loader;
