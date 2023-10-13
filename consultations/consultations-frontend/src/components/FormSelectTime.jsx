import React from 'react';
import { ButtonGroup, Button } from 'react-bootstrap';

const FormSelectTime = ({ handleConfirm }) => {
    return (
        <div>
            <ButtonGroup aria-label="Basic example" className="justify-content-end">
                <Button variant="secondary">Left</Button>
                <Button variant="secondary">Middle</Button>
                <Button variant="secondary" >Right</Button>
            </ButtonGroup>
        </div>
    );
};

export default FormSelectTime;