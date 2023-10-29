import React, {useState} from "react";
import {Col, Container, Form, Row, Spinner} from "react-bootstrap";
import MyButton from "./UI/button/MyButton";
import {useDispatch, useSelector} from "react-redux";
import {addConsultationInfo} from "../store/consultationSlice";

const FormCreateConsultation = ({aheadModalForm}) => {
    const consultationFullInfo = useSelector(state => state.consultationInfo.consultationInfo)
    const isLoading = useSelector(state => state.consultationInfo.loading)
    const dispatch = useDispatch()
    const [validationError, setValidationError] = useState({isChild:true, isNumber: true});
    function getErrors(error) {
        if (error === "age") {
            return <p>Возраст от 0 до 8</p>;
        } else if (error === "number") {
            return <p>Введите корректный номер</p>;
        } else {
            return null;
        }
    }
    function sendData(e) {
        e.preventDefault()
        let errors = validationError
        let hasError = false
        if (Number(consultationFullInfo.child_age) > 8) {
            errors = ({...errors, isChild: false})
            hasError = true
        }
        else {
            errors = ({...errors, isChild: true})
        }
        if (consultationFullInfo.phone_number.includes('+') &&
            consultationFullInfo.phone_number.length === 12) {
            errors = ({...errors, isNumber: true})
        }
        else {
            errors = ({...errors, isNumber: false})
            hasError = true
        }

        if (!hasError) {
            setValidationError({})
            aheadModalForm()
        }
        else {
            setValidationError(errors)
        }
    }

    return (
        <div>
            <Container>
                <Form onSubmit={(e) => sendData(e)}>
                    <Row>
                        <Col>
                            <Form.Group className="mb-3">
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
                            >
                                <Form.Label>Контактный телефон</Form.Label>
                                <Form.Control
                                    type="text"
                                    placeholder="Введине номер"
                                    required
                                    value={consultationFullInfo.phone_number}
                                    isInvalid={!validationError?.isNumber}
                                    onChange={(e) => dispatch(addConsultationInfo({key: 'phone_number', value: e.target.value}))}
                                />
                                {!validationError['isNumber'] && <Form.Control.Feedback type='invalid'>
                                    {getErrors("number")}
                                </Form.Control.Feedback>}
                            </Form.Group>
                        </Col>
                    </Row>
                    <Row>
                        <Col>
                            <Form.Group
                                className="mb-3">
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
                            <Form.Group
                                className="mb-3">
                                <Form.Label>Возраст ребенка</Form.Label>
                                <Form.Control
                                    type="number"
                                    placeholder="Введите возраст ребенка"
                                    value={consultationFullInfo.child_age}
                                    required
                                    isInvalid={!validationError?.isChild}
                                    onChange={(e) => dispatch(addConsultationInfo({key: 'child_age', value: e.target.value}))}
                                />
                                {!validationError['isChild'] && <Form.Control.Feedback type='invalid'>
                                    {getErrors("number")}
                                </Form.Control.Feedback>}
                            </Form.Group>
                        </Col>
                    </Row>
                    <Row className="mt-3">
                        <Col>
                            <Form.Group
                                className="mb-3"
                            >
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