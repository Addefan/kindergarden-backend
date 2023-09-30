import React, {Fragment, useEffect} from 'react';
import {Button, Card, Col, Container, Form, Row} from "react-bootstrap";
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
import { checkRangesIntersection } from '../utils/checkRangesIntersection.js';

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


  const addNewRange = () => {
    dispatch(setResults([...ranges, {...emptyRange, id: Date.now()}]));
  }

  useEffect(() => {
    dispatch(loadRanges());
  }, [])

  const prevDefault = (e) => {
    e.preventDefault();
  }

  return (
      <Container className="d-flex flex-column align-items-center mb-5 mt-5">
        <Card className="d-flex flex-column p-sm-3 gap-2 w-100">
          {!isLoading && <>
            <Form className='m-sm-2 d-flex flex-column gap-2' onSubmit={prevDefault}>
              <Row>
                <Col className='col-sm-1'>Балл от</Col>
                <Col className='col-sm-1'>Балл до</Col>
                <Col className='col-lg'>Формулировка</Col>
              </Row>
              {ranges.slice().map(range => (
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
                      >
                      </Form.Control>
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
                      >
                      </Form.Control>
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
                                  console.log(checkRangesIntersection(range.score_from, range.score_to, ranges))
                                  if (range.score_from && range.score_from >=0
                                      && range.score_to && range.score_to >0
                                      && range.interpretation_text
                                      && range.score_from < range.score_to
                                      && !checkRangesIntersection(range.score_from, range.score_to,ranges.filter((rangeFromRanges) => range.id !== rangeFromRanges.id)))
                                  {
                                  const updatedRange = {...range, isEditing: false};
                                  const updatedRanges = ranges.map(r =>
                                    r.id === range.id ? updatedRange : r
                                  )
                                  dispatch(setResults(updatedRanges))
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
                                }}}>
                          <div className="w-custom">
                            <span className="me-1">Сохранить</span>
                            <Check/> {/* Измените размер по вашему усмотрению */}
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