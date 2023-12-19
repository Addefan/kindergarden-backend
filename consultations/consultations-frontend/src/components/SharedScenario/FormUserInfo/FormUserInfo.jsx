import React, {useState} from "react";
import {Col, Container, Form, Row, Spinner} from "react-bootstrap";
import MyButton from "../../UI/button/MyButton.jsx";
import {useDispatch} from "react-redux";
import {getErrors, validationData} from "./utils/errorsHandler.jsx";

const FormUserInfo = ({userInfo, addHandler,  submitModalForm=null, isLoading=false}) => {
    const dispatch = useDispatch()
    const [validationError, setValidationError] = useState({isChild:true, isNumber: true});

    function sendForm (e, userInfo, validationError, setValidationError, submitModalForm) {
        e.preventDefault()
        let validationResult = validationData(userInfo, validationError)
        if (!validationResult.hasError) {
            setValidationError({})
            submitModalForm()
        }
        else {
            setValidationError(validationResult.errors)
        }
    }

    return (
        <div>
            <Container>
                <Form onSubmit={(e) => sendForm(e, userInfo, validationError, setValidationError, submitModalForm)}>
                    <Row>
                        <Col>
                            <Form.Group className="mb-3">
                                <Form.Label>Фамилия, Имя, Отчество</Form.Label>
                                <Form.Control
                                    type="text"
                                    placeholder="Введите ФИО"
                                    autoFocus
                                    required
                                    value={userInfo.full_name}
                                    onChange={(e) => dispatch(addHandler({key: 'full_name', value: e.target.value}))}
                                />
                            </Form.Group>
                        </Col>
                        <Col>
                            <Form.Group
                                className="mb-3"
                            >
                                <Form.Label>Контактный телефон</Form.Label>
                                <Form.Control
                                    type="tel"
                                    placeholder="Введите номер"
                                    required
                                    value={userInfo.phone_number}
                                    isInvalid={!validationError?.isNumber}
                                    onChange={(e) => dispatch(addHandler({key: 'phone_number', value: e.target.value}))}
                                />
                                {!validationError['isNumber'] && <Form.Control.Feedback type='invalid' className='invalid'>
                                    {getErrors("number")}
                                </Form.Control.Feedback>}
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
                                    value={userInfo.email}
                                    required
                                    onChange={(e) => dispatch(addHandler({key: 'email', value: e.target.value}))}
                                />
                            </Form.Group>
                        </Col>
                        <Col>
                            <Form.Group>
                                <Form.Label>Возраст ребенка</Form.Label>
                                <Form.Control
                                    type="number"
                                    placeholder="Введите возраст ребенка"
                                    value={userInfo.child_age}
                                    required
                                    isInvalid={!validationError?.isChild}
                                    onChange={(e) => dispatch(addHandler({key: 'child_age', value: e.target.value}))}
                                />
                                {!validationError['isChild'] && <Form.Control.Feedback type='invalid' className='invalid'>
                                    {getErrors("age")}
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
                                              value={userInfo.reason}
                                              onChange={(e) => dispatch(addHandler({key: 'reason', value: e.target.value}))}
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
export default FormUserInfo