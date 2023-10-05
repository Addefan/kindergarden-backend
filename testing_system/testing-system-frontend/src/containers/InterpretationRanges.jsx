import React, {Fragment, useEffect, useState} from 'react';
import {Alert, Button, Card, Col, Container, Form, Row} from "react-bootstrap";
import {Check, Pencil, Trash} from "react-bootstrap-icons";
import {useDispatch, useSelector} from "react-redux";
import {
  addRange,
  deleteRange,
  editRange,
  loadRanges,
  selectIsLoading,
  selectRanges,
  setResults
} from "../store/ranges.js";
import {
  checkForDuplicateRanges,
  checkForPositiveValue, checkForRightPosition,
  checkRangesIntersection
} from '../utils/checkRangesIntersection.js';
import {selectResults} from "../store/questions.js";

export const InterpretationRanges = () => {
  const dispatch = useDispatch();
  const emptyRange = {
    score_from: '',
    score_to: '',
    interpretation_text: '',
    isEditing: true,
    id: Date.now(),
    is_created: true
  }
  const ranges = useSelector(selectRanges);
  const isLoading = useSelector(selectIsLoading);
  const questions = useSelector(selectResults);
  const [isShowAlert, setIsShowAlert] = useState(false)

  const addNewRange = () => {
    if (questions.length === 0) {
      setIsShowAlert(true)
      setTimeout(() => {
        setIsShowAlert(false);
      }, 5000);
    }
    else {
      dispatch(setResults([...ranges, {...emptyRange, id: Date.now()}]));
    }
  }

  useEffect(() => {
    dispatch(loadRanges());
  }, [])

  const prevDefault = (e) => {
    e.preventDefault();
  }
  const [validationErrors, setValidationErrors] = useState([]);

  return (
      <Container className="d-flex flex-column align-items-center mb-5 mt-5">
        {isShowAlert && <Alert variant="danger" className="w-100">Добавьте сначала вопросы</Alert>}
        <Card className="d-flex flex-column p-sm-3 gap-2 w-100">
          {!isLoading && <>
            <Form className='m-sm-2 d-flex flex-column gap-2 ' onSubmit={prevDefault}>
              <Row>
                <Col className='col-sm-1'>Балл от</Col>
                <Col className='col-sm-1'>Балл до</Col>
                <Col className='col-lg'>Формулировка</Col>
              </Row>
              {ranges.slice().sort((a, b) => a.id > b.id ? 1: -1).map(range => (
                <Fragment key={range.id}>
                  <Row>
                    <Col className='p-0 col-sm-1'>
                      <Form.Control
                        className='border-radius-right-0'
                        as='input'
                        required
                        type='number'
                        placeholder='Балл от'
                        value={range.score_from}
                        disabled={!range.isEditing}
                        onChange={(e) => {
                          const updatedRange = {...range, score_from: e.target.value};
                          const updatedRanges = ranges.map(r =>
                            r.id === range.id ? updatedRange : r
                          )
                          dispatch(setResults(updatedRanges))

                        }}
                        isInvalid={validationErrors.some(
                            (error) => error.id === range.id && (error.isDuplicate || error.isIntersected || !error.isPositive || !error.isRightPosition)
                        )}
                      >
                      </Form.Control>
                      <Form.Control.Feedback type='invalid'>
                        {validationErrors.map( (error) => {
                          if (error.id === range.id){
                            if (!error.isRightPosition) {
                              return <p>В порядке возрастания</p>;
                            } else if (!error.isPositive) {
                              return <p>Положительные значения</p>;
                            } else if (error.isDuplicate) {
                              return <p>Дублирование диапазона</p>;
                            } else if (error.isIntersected) {
                              return <p>Пересечение диапазонов</p>;
                            } else {
                              return null;
                            }
                          }
                        })}
                      </Form.Control.Feedback>
                    </Col>
                    <Col className='p-0 col-sm-1'>
                      <Form.Control
                        className='border-radius-left-0 border-radius-right-0'
                        as='input'
                        required
                        type='number'
                        placeholder='Балл до'
                        value={range.score_to}
                        disabled={!range.isEditing}
                        onChange={(e) => {
                          const updatedRange = {...range, score_to: e.target.value};
                          const updatedRanges = ranges.map(r =>
                            r.id === range.id ? updatedRange : r
                          )
                          dispatch(setResults(updatedRanges))
                        }}
                        isInvalid={validationErrors.some(
                            (error) => error.id === range.id && (error.isDuplicate || error.isIntersected || !error.isPositive || !error.isRightPosition)
                        )}
                      >
                      </Form.Control>
                      <Form.Control.Feedback type='invalid'>
                        {validationErrors.map((error) => {
                          if (error.id === range.id){
                            if (!error.isRightPosition) {
                              return <p>В порядке возрастания</p>;
                            } else if (!error.isPositive) {
                              return <p>Положительные значения</p>;
                            } else if (error.isDuplicate) {
                              return <p>Дублирование диапазона</p>;
                            } else if (error.isIntersected) {
                              return <p>Пересечение диапазонов</p>;
                            } else {
                              return null;
                            }
                          }
                        })}
                      </Form.Control.Feedback>
                    </Col>
                    <Col className='p-0'>
                      <Form.Control
                        as='input'
                        required
                        placeholder='Формулировка'
                        className='border-radius-left-0 border-radius-right-0'
                        value={range.interpretation_text}
                        disabled={!range.isEditing}
                        onChange={(e) => {
                          const updatedRange = {...range, interpretation_text: e.target.value};
                          const updatedRanges = ranges.map(r =>
                            r.id === range.id ? updatedRange : r
                          )
                          dispatch(setResults(updatedRanges))
                        }}
                      >
                      </Form.Control>
                    </Col>
                    <Col className='p-0 col-sm-auto'>
                      {!range.isEditing &&
                        <Button className='border-radius-left-0 border-radius-right-0'
                                variant='outline-primary'
                                onClick={() => {
                                  const updatedRange = {...range, isEditing: true};
                                  const updatedRanges = ranges.map(r =>
                                    r.id === range.id ? updatedRange : r
                                  )
                                  dispatch(setResults(updatedRanges))
                                }}>
                          <div className="w-custom">
                            <span className="me-2">Изменить</span>
                            <Pencil/>
                          </div>
                        </Button>
                      }
                      {range.isEditing &&
                        <Button className='border-radius-left-0 border-radius-right-0'
                                type='submit'
                                variant='outline-success'
                                onClick={() => {
                                  const isDuplicate = checkForDuplicateRanges(range.score_from, range.score_to, ranges.filter((rangeFromRanges) => range.id !== rangeFromRanges.id));
                                  const isPositive = checkForPositiveValue(range.score_from, range.score_to)
                                  const isIntersected = checkRangesIntersection(range.score_from, range.score_to,ranges.filter((rangeFromRanges) => range.id !== rangeFromRanges.id))
                                  const isRightPosition = checkForRightPosition(range.score_from, range.score_to)
                                  if (range.score_from && range.score_to && range.interpretation_text
                                      && isPositive && isRightPosition && !isDuplicate && !isIntersected)
                                  {
                                  const updatedRange = {...range, isEditing: false};
                                  const updatedRanges = ranges.map(r =>
                                    r.id === range.id ? updatedRange : r
                                  )
                                  dispatch(setResults(updatedRanges))
                                  setValidationErrors(validationErrors.filter((error) => range.id !== error.id))
                                  if (range.is_created) {
                                    const updatedRange = {...range, is_created: false, isEditing: false};
                                    const updatedRanges = ranges.map(r =>
                                      r.id === range.id ? updatedRange : r
                                    )
                                    dispatch(setResults(updatedRanges))
                                    dispatch(addRange(updatedRange.score_from,
                                      updatedRange.score_to,
                                      updatedRange.interpretation_text, updatedRange.id))
                                  } else {
                                    dispatch(editRange(updatedRange))
                                  }
                                }
                                else {
                                    const errors = validationErrors.filter((error) => error.id !== range.id)
                                    setValidationErrors([...errors,
                                      { id: range.id, isDuplicate, isPositive, isIntersected, isRightPosition}])
                                    console.log(validationErrors);
                                  }}}>
                          <div className="w-custom">
                            <span className="me-1">Сохранить</span>
                            <Check/>
                          </div>
                        </Button>
                      }
                    </Col>
                    <Col className='p-0 col-sm-auto'>
                      <Button className='border-radius-left-0'
                              variant='outline-danger'
                              onClick={() => {
                                if (!range.is_created)
                                  dispatch(deleteRange(range.id))
                                dispatch(setResults(ranges.filter(r => {
                                  return r.id !== range.id
                                })))
                              }}>
                        <Trash/>
                      </Button>
                    </Col>
                  </Row>
                </Fragment>
              ))}
            </Form>
            <Button size='sm' onClick={addNewRange}>Добавить диапазон значений</Button>
            <Button size='sm' variant='success' onClick={() => {
              window.location.href = '/testing_system/tests'
            }}>Закончить создание теста</Button>
          </>
          }
          {isLoading && <h3>Загрузка...</h3>}
        </Card>
      </Container>
  )
}