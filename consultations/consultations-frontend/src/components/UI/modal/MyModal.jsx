import React from "react";
import Modal from 'react-bootstrap/Modal';
import './styles.css'
const MyModal = ({title, show, handleClose, children}) => {
    return (
        <Modal show={show} onHide={() => handleClose(false)}
               size="lg"
               aria-labelledby="contained-modal-title-vcenter"
               centered>
            <Modal.Header closeButton>
                <Modal.Title>{title}</Modal.Title>
            </Modal.Header>
            <Modal.Body className="my-modal">
                {children}
            </Modal.Body>
        </Modal>
    )
}
export default MyModal