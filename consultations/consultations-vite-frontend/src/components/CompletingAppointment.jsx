import MyButton from "./UI/button/MyButton";

const completingAppointment = ({closeFunction, result}) => {

    return(
        <div className="d-flex flex-column justify-content-center align-items-center">
            <strong className="mb-3">Вы {result} на консультацию!</strong>
            <MyButton onClick={() => closeFunction()} className="mybtn-active w-25">Закрыть</MyButton>
        </div>
    )
}
export default completingAppointment