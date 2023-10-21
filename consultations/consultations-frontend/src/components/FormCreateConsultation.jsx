import React from "react";
import {Col, Container, Form, Row} from "react-bootstrap";
import MyButton from "./UI/button/MyButton";

const FormCreateConsultation = ({aheadModalForm}) => {
    return (
        <div>
            <Container>
                <Form>
                    <Row>
                        <Col>
                            <Form.Group className="mb-3" controlId="exampleForm.ControlInput1">
                                <Form.Label>Фамилия, Имя, Отчество</Form.Label>
                                <Form.Control
                                    type="text"
                                    placeholder="Введите ФИО"
                                    autoFocus
                                />
                            </Form.Group>
                        </Col>
                        <Col>
                            <Form.Group
                                className="mb-3"
                                controlId="exampleForm.ControlTextarea1"
                            >
                                <Form.Label>Контактный телефон</Form.Label>
                                <Form.Control
                                    type="text"
                                    placeholder="Введине номер"
                                />
                            </Form.Group>
                        </Col>
                    </Row>
                    <Row>
                        <Col>
                            <Form.Group>
                                <Form.Label>Электронная почта</Form.Label>
                                <Form.Control
                                    type="email"
                                    placeholder="Введите почту"
                                />
                            </Form.Group>
                        </Col>
                        <Col>
                            <Form.Group>
                                <Form.Label>Возраст ребенка</Form.Label>
                                <Form.Control
                                    type="text"
                                    placeholder="Введите возраст ребенка"
                                />
                            </Form.Group>
                        </Col>
                    </Row>
                    <Row className="mt-3">
                        <Col>
                            <Form.Group>
                                <Form.Label>Причина обращения</Form.Label>
                                <Form.Control as="textarea"
                                              placeholder="Введите причину обращения"
                                              rows={5}/>
                            </Form.Group>
                        </Col>
                    </Row>
                    <Row className="mt-3">
                            <Col>
                                <p className="small">Нажимая кнопку отправить, вы соглашаетесь с
                                    <a href={""}> условиями на обработку персональных данных</a></p>
                            </Col>
                            <Col className="d-flex align-items-center justify-content-end">
                                <MyButton type="button" className="w-75 float-end mybtn-active" onClick={() => aheadModalForm()}>
                                    Отправить
                                </MyButton>
                            </Col>
                    </Row>
                </Form>
            </Container>
        </div>
    )
}
export default FormCreateConsultation