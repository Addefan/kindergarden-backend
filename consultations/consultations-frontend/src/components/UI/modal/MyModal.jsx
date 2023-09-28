import React, {useState} from "react";
import Modal from 'react-bootstrap/Modal';
import MyButton from "../button/MyButton";
import {Form} from "react-bootstrap";
const MyModal = ({title, show, handleClose, handleConfirm, children}) => {

    const closeFunction = () => handleClose(false);
    return (
        <Modal show={show} onHide={closeFunction}
               size="lg"
               aria-labelledby="contained-modal-title-vcenter"
               centered>
            <Modal.Header closeButton>
                <Modal.Title>{title}</Modal.Title>
            </Modal.Header>
            <Modal.Body>
                {children}
            </Modal.Body>
            <Modal.Footer>
                <MyButton onClick={() => handleClose(false)}>
                    Закрыть
                </MyButton>
                <MyButton onClick={() => handleConfirm()}>
                    Отправить
                </MyButton>
            </Modal.Footer>
        </Modal>
    )
}
export default MyModal