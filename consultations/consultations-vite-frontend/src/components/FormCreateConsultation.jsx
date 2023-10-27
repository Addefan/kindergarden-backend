import React from "react";
import {Col, Container, Form, Row, Spinner} from "react-bootstrap";
import MyButton from "./UI/button/MyButton";
import {useDispatch, useSelector} from "react-redux";
import {addConsultationInfo} from "../store/consultationSlice";

const FormCreateConsultation = ({aheadModalForm}) => {
    const consultationFullInfo = useSelector(state => state.consultationInfo.consultationInfo)
    const isLoading = useSelector(state => state.consultationInfo.loading)
    const dispatch = useDispatch()

    return (
        <div>
            <Container>
                <Form onSubmit={(e) => aheadModalForm(e)}>
                    <Row>
                        <Col>
                            <Form.Group className="mb-3" controlId="exampleForm.ControlInput1">
                                <Form.Label>Фамилия, Имя, Отчество</Form.Label>
                                <Form.Control
                                    type="text"
                                    placeholder="Введите ФИО"
                                    autoFocus
                                    required
                                    value={consultationFullInfo.full_name}
                                    onChange={(e) => dispatch(addConsultationInfo({key: 'full_name', value: e.target.value}))}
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
                                    required
                                    value={consultationFullInfo.phone_number}
                                    onChange={(e) => dispatch(addConsultationInfo({key: 'phone_number', value: e.target.value}))}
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
                                    value={consultationFullInfo.email}
                                    required
                                    onChange={(e) => dispatch(addConsultationInfo({key: 'email', value: e.target.value}))}
                                />
                            </Form.Group>
                        </Col>
                        <Col>
                            <Form.Group>
                                <Form.Label>Возраст ребенка</Form.Label>
                                <Form.Control
                                    type="number"
                                    placeholder="Введите возраст ребенка"
                                    value={consultationFullInfo.child_age}
                                    required
                                    onChange={(e) => dispatch(addConsultationInfo({key: 'child_age', value: e.target.value}))}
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
                                              rows={5}
                                              value={consultationFullInfo.reason}
                                              onChange={(e) => dispatch(addConsultationInfo({key: 'reason', value: e.target.value}))}
                                />
                            </Form.Group>
                        </Col>
                    </Row>
                    <Row className="mt-3">
                            <Col>
                                <p className="small">Нажимая кнопку отправить, вы соглашаетесь с
                                    <a href={""}> условиями на обработку персональных данных</a></p>
                            </Col>
                            <Col className="d-flex align-items-center justify-content-end">
                                {isLoading ?
                                    <MyButton type="button" className={`${isLoading ? "mybtn" : "mybtn-active"} w-75 float-end`} disabled>
                                    <Spinner
                                        as="span"
                                        animation="grow"
                                        size="sm"
                                        role="status"
                                        aria-hidden="true"
                                    />
                                    Загрузка...
                                    </MyButton> :
                                    <MyButton disabled={isLoading} className={`${isLoading ? "mybtn" : "mybtn-active"} w-75 float-end`}>
                                        Отправить
                                    </MyButton>
                                }
                            </Col>
                    </Row>
                </Form>
            </Container>
        </div>
    )
}
export default FormCreateConsultation